from pathlib import Path
import unittest


class WindowsExecutableTests(unittest.TestCase):
    def test_inno_setup_package_embeds_safe_staging_payload(self):
        script = (Path(__file__).parents[1] / "installers" / "windows" / "conteo-saraguro.iss").read_text()
        self.assertIn('OutputBaseFilename=Conteo-Saraguro-Setup', script)
        self.assertIn('install.ps1', script)
        self.assertIn('Docker Desktop', script)
        self.assertIn('DestDir: "{tmp}\\{#PayloadDir}"', script)
        self.assertIn('Explicit runtime allowlist', script)
        self.assertIn('Source: "..\\..\\catalogs\\*"', script)
        self.assertIn('Source: "install.ps1"', script)
        self.assertNotIn('Source: "..\\..\\*"', script)
        self.assertNotIn('DestDir: "{localappdata}', script)

    def test_installer_fails_when_the_embedded_script_fails(self):
        script = (Path(__file__).parents[1] / "installers" / "windows" / "conteo-saraguro.iss").read_text()
        self.assertIn("procedure CurStepChanged", script)
        self.assertIn("ResultCode <> 0", script)
        self.assertIn("RaiseException", script)
        self.assertNotIn("[Run]", script)

    def test_workflow_compiles_and_publishes_the_executable(self):
        workflow = (Path(__file__).parents[1] / ".github" / "workflows" / "build-windows-installer.yml").read_text()
        self.assertIn("windows-latest", workflow)
        self.assertIn("--version=6.2.2", workflow)
        self.assertIn("conteo-saraguro.iss", workflow)
        self.assertIn("Conteo-Saraguro-Setup.exe", workflow)
        self.assertIn("actions/upload-artifact@v4", workflow)


if __name__ == "__main__":
    unittest.main()
