"""Scripts that add the virtual-printer CA to the slicers' printer.cer.

Bambu Studio and OrcaSlicer trust only the certificates in their own
``printer.cer``, and every slicer update or reinstall puts the stock file
back. Settings -> Virtual Printer offers these scripts for download with this
instance's CA written into them, so they need no API key and no connection to
Bambuddy: one for Windows (a ``.cmd`` that elevates itself and installs a task
that re-checks after updates) and one for Linux and macOS. The download
also carries the visible virtual printer entries and any access codes the
caller is allowed to export.
"""

import json
from base64 import b64encode
from dataclasses import dataclass
from pathlib import Path

_TEMPLATES = Path(__file__).resolve().parents[2] / "data" / "slicer_cert"

# platform -> template file, which is also the download's file name.
_PLATFORMS = {
    "windows": "bambuddy-slicer-cert.cmd",
    "unix": "bambuddy-slicer-cert.sh",
}

INSTALLER_PLATFORMS = tuple(_PLATFORMS)


@dataclass(frozen=True)
class SlicerCertInstaller:
    filename: str
    content: str


def build_slicer_cert_installer(
    platform: str, pem: str, fingerprint: str, printers: list[dict[str, str]] | None = None
) -> SlicerCertInstaller:
    """Return the script for ``platform`` with the CA in ``pem`` written into it.

    Raises ``KeyError`` for an unknown platform.
    """
    filename = _PLATFORMS[platform]
    template = (_TEMPLATES / filename).read_text(encoding="utf-8")
    # Keep printer names as data even when they contain shell syntax or quotes.
    printer_data = b64encode(json.dumps(printers or []).encode()).decode("ascii")
    content = (
        template.replace("__BAMBUDDY_CA_PEM__", pem.strip())
        .replace("__BAMBUDDY_CA_FINGERPRINT__", fingerprint)
        .replace("__BAMBUDDY_SETUP_PRINTERS__", printer_data)
    )
    if platform == "unix":
        registration = (_TEMPLATES / "register_printers.py").read_text(encoding="utf-8")
        content = content.replace("__BAMBUDDY_REGISTER_PRINTERS__", registration.rstrip())
    if filename.endswith(".cmd"):
        # cmd.exe misreads a batch file with bare LF line ends.
        content = content.replace("\r\n", "\n").replace("\n", "\r\n")
    return SlicerCertInstaller(filename=filename, content=content)
