# Electrum-DINGO

Electrum-DINGO is an independent Windows desktop wallet for Dingocoin (DINGO) mainnet. It uses Python, Qt and components from the Electrum Bitcoin wallet. It connects to Dingocoin Electrum servers over TLS. The server supplies history and confirmations. The wallet verifies the network genesis and the Dingocoin Core checkpoint at height 1,420,369 and does not independently validate the full header chain for each transaction.

## Windows downloads

Download the Windows packages from the [latest GitHub release](https://github.com/AltForger/Electrum-DINGO/releases/latest).

- **Setup** installs the wallet for the current Windows user. Wallet data lives in `%LOCALAPPDATA%\Electrum-DINGO`.
- **Portable** runs directly from a writable folder. Keep the executable beside its existing `Electrum-DINGO-data` folder when updating.

The Windows x64 downloads are unsigned.

Since 0.1.1, opening a wallet checks GitHub for a newer stable release. A button above the tabs opens that release in your browser. The check repeats every six hours while the wallet is open, or after one hour if GitHub is unavailable. Installation remains manual.

Create a wallet or restore an existing one in the startup wizard. Back up the recovery information for your wallet type before receiving funds. Use **Network** to inspect or select an Electrum server.

## Wallet interface

To freeze a specific unspent output, enable **View → Coins** and tick **Frozen** on its row. Clear the checkbox to spend it again. Frozen DINGO remains in the displayed balance. Payments and **Max** use only unfrozen outputs. Freeze selections are stored in the encrypted wallet file and its backups; restoring only the seed starts with no frozen outputs.

The wallet follows the Windows display-language preference at startup. It uses the first supported language in that list and falls back to English. The interface includes 57 languages and regional or script variants. Translations are bundled with the application and work offline. The screenshots below show the English interface.

Choose a standard wallet, a multisignature wallet, or import Dingocoin addresses and private keys in the setup wizard.

![Wallet type selection in the setup wizard](docs/screenshots/wallet-setup.png)

The Send tab includes the recipient, description and DINGO amount, along with saved payment drafts.

![Send tab in a demonstration wallet](docs/screenshots/send-dingo.png)

The Ledger integration uses the Dogecoin device app and the legacy account path used by the Dingocoin browser wallet. The device shows DOGE units. Hardware signing has only been exercised with a simulated device.

## Build the Windows release

Use Windows x64, 64-bit Python 3.13, a MinGW-w64 x86-64 GCC toolchain and NSIS 3 with the Russian and English Modern UI language files. Put GCC and makensis on PATH or pass their full paths to the build script.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-win64.lock
.\build-windows.ps1
```

The build fetches the pinned libsecp256k1 sources and verifies their SHA-256 before compiling. It runs the offline tests, builds both wallet binaries and packages the installer in the versioned directory under `dist`. The version used by Qt, the network client, Windows file properties and the installer is defined in `dingo_version.py`.

## Licenses and sources

The AltForge application code is licensed under the [MIT License](LICENSE). The Windows distribution includes GPLv3 PyQt6 and other third-party components. The combined distribution is provided under GPLv3, with each component retaining its own license. See [dependency sources and versions](DEPENDENCIES.md) and the [license texts](licenses/).

Interface translations include strings from the Electrum 4.8.4 locale catalogs and machine-assisted translations for wallet-specific terms. Corrections to individual languages are welcome.
