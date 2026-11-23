"""Send 2 regtest DINGO with wallet code and independently confirm the outputs in Core."""
import argparse
import base64
import json
from pathlib import Path
import secrets
import sys
from tempfile import TemporaryDirectory
from urllib.error import HTTPError
from urllib.request import Request, urlopen

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from desktop_wallet import Wallet, prepare, broadcast, Coin, Snapshot
from dingo_wallet import create_phrase, COIN
from mainnet_electrum import ServerError


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--datadir", type=Path, required=True)
    parser.add_argument("--rpcport", type=int, required=True)
    args = parser.parse_args()
    cookie = (args.datadir / "regtest" / ".cookie").read_bytes().strip()
    auth = base64.b64encode(cookie).decode()

    def rpc(method, *params):
        req = Request(f"http://127.0.0.1:{args.rpcport}",
                      data=json.dumps(dict(method=method, params=params, id=1)).encode(),
                      headers={"Authorization": "Basic " + auth, "Content-Type": "application/json"})
        try:
            with urlopen(req, timeout=60) as response:
                return json.load(response)["result"]
        except HTTPError as error:
            raise ServerError(json.load(error)["error"]["message"]) from None

    if rpc("getblockchaininfo")["chain"] != "regtest":
        raise ValueError("Expected a private Dingocoin regtest node")

    class CoreTransport:
        def call(self, method, params):
            methods = {"blockchain.transaction.get": "getrawtransaction",
                       "blockchain.transaction.broadcast": "sendrawtransaction"}
            return rpc(methods[method], *params)

    def run(operation):
        return operation(CoreTransport())

    with TemporaryDirectory() as temp:
        directory = Path(temp)
        words = create_phrase()
        password = secrets.token_urlsafe()
        sender = Wallet.create(directory / "source", words, password, "regtest")
        restored = Wallet.create(directory / "recovered", words, password, "regtest")
        receiver = Wallet.create(directory / "receiver", create_phrase(), password, "regtest")
        address, destination = sender.address(0, 0), receiver.address(0, 0)
        assert address == restored.address(0, 0)
        rpc("generate", 105)
        funding = rpc("sendtoaddress", address, 5)
        rpc("generate", 1)
        parent = rpc("getrawtransaction", funding, True)
        output = next(o for o in parent["vout"] if address in o["scriptPubKey"]["addresses"])
        coin = Coin(funding, output["n"], 5 * COIN, 0, 0)
        payment = prepare(restored, Snapshot(5 * COIN, 0, [coin], [1, 0]), destination, 2 * COIN, run=run)
        broadcast(payment, "regtest", run=run)
        assert payment["txid"] in rpc("getrawmempool")
        rpc("generate", 1)
        broadcast(payment, "regtest", run=run)
        outputs = [rpc("gettxout", payment["txid"], i) for i in range(2)]
        assert all(o["confirmations"] >= 1 for o in outputs)
        expected = {destination: 2 * COIN, restored.address(1, 0): 3 * COIN - payment["fee"]}
        assert {o["scriptPubKey"]["addresses"][0]: round(o["value"] * COIN) for o in outputs} == expected
        print("Confirmed 2 regtest DINGO. TXID", payment["txid"], "fee", payment["fee"] / COIN)


if __name__ == "__main__":
    main()
