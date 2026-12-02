"""Setup script for the Orion Finance Python SDK."""

import hashlib
import os
import shutil
import urllib.request

from setuptools import find_packages, setup
from setuptools.command.build_py import build_py

DEFAULT_ABI_VERSION = "abis-v2.7.10"

# SHA-256 of each ABI in the DEFAULT_ABI_VERSION release. A download that does not
# match is deleted and the build fails, so a replaced release asset cannot silently
# change the ABIs this package ships. When bumping DEFAULT_ABI_VERSION, regenerate
# these from the new release and cross-check them against contract-abis.tar.gz.
ABI_SHA256 = {
    "OrionConfig": "c793f225700e3f76bc6db0427f39f9343ee10faec5433a882c7349b8b3a4b708",
    "TransparentVaultFactory": "c0e1c8dc2c485b34a070d019ba64445c2bcda3b819fef4497d26e4921b7c4f64",
    "EncryptedVaultFactory": "4783e451e9b13fb87bfc1b16d2e1baa250cd7380e381dd978f0f6f80e14b4a38",
    "OrionVault": "ac6d85af803cbb9b7726664eec4f854e547ebac45e3fab04474e23de9c4eb5b6",
    "OrionTransparentVault": "19748cbbcff5a421ef8c3ed39b5564cf7231fbb7aba78727231094d0378870d9",
    "OrionEncryptedVault": "b0a6d34c042b73e437372b6c0e452430f370bbf1adcde3af0e1d15b73a2af4db",
    "LiquidityOrchestrator": "aac6fad423266222a0d3bd71d8196de15b27fdc091762fc418e77dc5751468cf",
    "PriceAdapterRegistry": "f29b443f083a7c274171912ade4201a274758b6b1da2a4946c0341577a0afa06",
    "ErrorsLib": "17c6feefccfef8d47c24228a6c99db3d0f65cc5922cbd87618c4be711929a41d",
    "IExecutionAdapter": "91130a6b93d8c72ad43972b6a7900dd9ef7f44ab9d7ee9378fd16a491d1868f8",
    "IOrionDepositAccessControl": "e699be12625ee96d1537fcbb0eb616bc9c1f656ca6b019048ba0bcec061c5e34",
    "IOrionHolderAccessControl": "adef7fc2eea0d79afe48566c7f2faf8527dbd496d7a533ad8c7810193733438c",
    "IOrionTransferAccessControl": "b44c4d0bfedc38bbbdecb6e1318609d7919900c4ff1ce74304ae267391949bfd",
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
