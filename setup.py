"""Setup script for the Orion Finance Python SDK."""

import hashlib
import os
import shutil
import urllib.request

from setuptools import find_packages, setup
from setuptools.command.build_py import build_py

DEFAULT_ABI_VERSION = "abis-v2.9.2"

# SHA-256 of each ABI in the DEFAULT_ABI_VERSION release. A download that does not
# match is deleted and the build fails, so a replaced release asset cannot silently
# change the ABIs this package ships. When bumping DEFAULT_ABI_VERSION, regenerate
# these from the new release and cross-check them against contract-abis.tar.gz.
ABI_SHA256 = {
    "OrionConfig": "168d58b9c73088ea54c87185585a3fd840e03e0549843321fe1e34949f82d3c5",
    "TransparentVaultFactory": "ce2d233906f13e1119f8508ca388c5800504aac87e085cf2f3635d1acb89b499",
    "EncryptedVaultFactory": "3eafd198fa34b7e55c5064b434823dcb7c37fcaa1070b4c8431e1ed90053ccee",
    "OrionVault": "ac6d85af803cbb9b7726664eec4f854e547ebac45e3fab04474e23de9c4eb5b6",
    "OrionTransparentVault": "cfbf7073486fed88b7807d9b3043ff976fc36459eabe199d5829c56ce2bed7e4",
    "OrionEncryptedVault": "ba6583ccf33601142e9ff732c7ffc267d4511c8eec62dd16a4ad2b9ce7e1d640",
    "LiquidityOrchestrator": "793988238cb0f6aad3aa4bd32ab3a891028c715393724d347c4cd91f4c8df667",
    "PriceAdapterRegistry": "41a579527146131980eb53ea1a086d74b8eedd0be4dc2a3c1ff9667af40a9acf",
    "ErrorsLib": "82efcbf93bbd10ea7158c12116d4a88d1ea8d33a4ac1943b1db6207944525f96",
    "IExecutionAdapter": "91130a6b93d8c72ad43972b6a7900dd9ef7f44ab9d7ee9378fd16a491d1868f8",
    "IOrionDepositAccessControl": "e699be12625ee96d1537fcbb0eb616bc9c1f656ca6b019048ba0bcec061c5e34",
    "IOrionHolderAccessControl": "adef7fc2eea0d79afe48566c7f2faf8527dbd496d7a533ad8c7810193733438c",
    "IOrionTransferAccessControl": "907ec9655c8177212620da5ae1d4886ae585c3826a5e2021f3d2f202440631fd",
}


def _sha256(path):
    """Return the hex SHA-256 digest of a file."""
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


class CustomBuild(build_py):
    """Download the Orion Finance contracts ABIs."""

    def run(self):
        """Run the build process."""
        self.download_abis()
        super().run()
        self.copy_abis_to_package()

    def download_abis(self):
        """Download the Orion Finance contracts ABIs and verify their checksums."""
        os.makedirs("python/abis", exist_ok=True)

        base_url = (
            "https://github.com/OrionFinanceAI/protocol/releases/download/"
            f"{DEFAULT_ABI_VERSION}"
        )

        for contract, expected in ABI_SHA256.items():
            url = f"{base_url}/{contract}.json"
            dest = f"python/abis/{contract}.json"
            print(f"Downloading {contract} ABI...")
            urllib.request.urlretrieve(url, dest)
            actual = _sha256(dest)
            if actual != expected:
                os.remove(dest)
                raise RuntimeError(
                    f"ABI checksum mismatch for {contract}: "
                    f"expected {expected}, got {actual}"
                )

    def copy_abis_to_package(self):
        """Copy ABI files into the package directory for distribution."""
        package_dir = os.path.join(self.build_lib, "orion_finance_sdk_py")
        abis_dir = os.path.join(package_dir, "abis")
        os.makedirs(abis_dir, exist_ok=True)

        # Copy all ABI files to the package directory
        python_abis_dir = "python/abis"
        for abi_file in os.listdir(python_abis_dir):
            if abi_file.endswith(".json"):
                py_path = os.path.join(python_abis_dir, abi_file)
                dst_path = os.path.join(abis_dir, abi_file)
                shutil.copy2(py_path, dst_path)


setup(
    cmdclass={
        "build_py": CustomBuild,
    },
    packages=find_packages(where="python"),
    package_dir={"": "python"},
    include_package_data=True,
)
