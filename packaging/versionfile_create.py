# Source - https://stackoverflow.com/a/70896544
# Posted by Olgierd Wiśniewski, modified by community. See post 'Timeline' for change history
# Retrieved 2026-12-17, License - CC BY-SA 4.0

import sys
from pathlib import Path
import pyinstaller_versionfile


PROJECT_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = PROJECT_ROOT / "src"

sys.path.insert(0, str(SRC_DIR))
from updater.version import APP_VERSION

pyinstaller_versionfile.create_versionfile(
    output_file="packaging/versionfile.txt",
    version=APP_VERSION,
    company_name="n1tr0xs",
    file_description="MOEX Bond Analyzer by n1tr0xs",
    internal_name="MOEX Bond Analyzer by n1tr0xs",
    legal_copyright="© n1tr0xs. All rights reserved.",
    original_filename="MOEX Bond Analyzer by n1tr0xs.exe",
    product_name="MOEX Bond Analyzer by n1tr0xs",
    translations=[1049, 1200],  # Russian (https://learn.microsoft.com/en-us/windows/win32/menurc/versioninfo-resource#:~:text=One%20of%20the%20following%20language%20codes)
)
