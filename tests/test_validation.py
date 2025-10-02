import unittest
from pathlib import Path
from multiext.validation import has_multipart_suffix, is_valid_multipart_suffix

class TestValidation(unittest.TestCase):

    def test_has_multipart_suffix(self):
        # True cases
        self.assertTrue(has_multipart_suffix("archive.tar.gz"))
        self.assertTrue(has_multipart_suffix(".config.json")) # ['.config', '.json']
        self.assertTrue(has_multipart_suffix("file.tar.gz.bak")) # ['.tar', '.gz', '.bak']
        self.assertTrue(has_multipart_suffix("path/to/archive.tar.gz"))
        self.assertTrue(has_multipart_suffix(Path("archive.tar.gz")))
        self.assertTrue(has_multipart_suffix(Path(".config.json")))

        # False cases
        self.assertFalse(has_multipart_suffix("image.jpeg")) # ['.jpeg']
        self.assertFalse(has_multipart_suffix("no_suffix_file")) # []
        self.assertFalse(has_multipart_suffix(".bashrc")) # ['.bashrc']
        self.assertFalse(has_multipart_suffix("")) # []
        self.assertFalse(has_multipart_suffix("file")) # []
        self.assertFalse(has_multipart_suffix(Path("image.jpeg")))
        self.assertFalse(has_multipart_suffix(Path(".bashrc")))
        self.assertFalse(has_multipart_suffix(Path("no_suffix_file")))
        self.assertFalse(has_multipart_suffix("path/to/image.jpeg"))
        self.assertFalse(has_multipart_suffix(".")) # No suffix parts
        self.assertFalse(has_multipart_suffix("..")) # No suffix parts
        self.assertFalse(has_multipart_suffix("...")) # No suffix parts, get_full_suffix is "..."
                                                      # get_suffix_parts for "..." -> full_suffix = "..."
                                                      # name = "...", full_suffix.count('.') = 3. Skip first if.
                                                      # name.startswith('.') T, name.count('.')=3 > 1. Enter second if.
                                                      # parts = name.split('.') -> ['', '', '', '']
                                                      # return [f".{p}" for p in parts if p] -> []
                                                      # So len is 0. Correct.


    def test_is_valid_multipart_suffix(self):
        valid_set = {".tar.gz", ".zip", ".tar.bz2"}
        valid_list = [".tar.gz", ".zip", ".tar.bz2"]

        # Valid cases with list/set
        self.assertTrue(is_valid_multipart_suffix("data.tar.gz", valid_set))
        self.assertTrue(is_valid_multipart_suffix("archive.zip", valid_list))
        self.assertTrue(is_valid_multipart_suffix(Path("data.tar.gz"), valid_set))

        # Valid cases with single string
        self.assertTrue(is_valid_multipart_suffix("archive.zip", ".zip"))
        self.assertTrue(is_valid_multipart_suffix(Path("archive.zip"), ".zip"))

        # Case-insensitivity for filename
        self.assertTrue(is_valid_multipart_suffix("data.TAR.GZ", valid_set))
        self.assertTrue(is_valid_multipart_suffix("ARCHIVE.ZIP", ".zip"))

        # Case-insensitivity for valid_suffixes
        self.assertTrue(is_valid_multipart_suffix("data.tar.gz", {".TAR.GZ", ".ZIP"}))
        self.assertTrue(is_valid_multipart_suffix("archive.zip", ".ZIP"))

        # Invalid cases
        self.assertFalse(is_valid_multipart_suffix("image.jpeg", valid_set))
        self.assertFalse(is_valid_multipart_suffix("archive.rar", ".zip"))
        self.assertFalse(is_valid_multipart_suffix("no_suffix_file", valid_set)) # No suffix
        self.assertFalse(is_valid_multipart_suffix(Path("image.jpeg"), valid_set))

        # Empty filename
        self.assertFalse(is_valid_multipart_suffix("", valid_set))
        self.assertFalse(is_valid_multipart_suffix("", ".zip"))

        # Empty valid_suffixes (set/list)
        self.assertFalse(is_valid_multipart_suffix("data.tar.gz", []))
        self.assertFalse(is_valid_multipart_suffix("data.tar.gz", set()))

        # Empty valid_suffixes (string) - note: an empty string suffix is not typically valid
        self.assertFalse(is_valid_multipart_suffix("data.tar.gz", ""))
        # A file without a suffix ("data") will have full_file_suffix = "", causing an early return False.
        # Thus, it cannot match any valid_suffix, including "".
        self.assertFalse(is_valid_multipart_suffix("data", ""))

        # Filenames like ".bashrc", ".config.json"
        self.assertTrue(is_valid_multipart_suffix(".bashrc", {".bashrc", ".sh"}))
        self.assertTrue(is_valid_multipart_suffix(".bashrc", ".bashrc"))
        self.assertFalse(is_valid_multipart_suffix(".bashrc", ".config.json"))
        self.assertTrue(is_valid_multipart_suffix(".config.json", {".config.json"}))
        self.assertTrue(is_valid_multipart_suffix(".config.json", ".config.json"))
        self.assertTrue(is_valid_multipart_suffix(Path(".config.json"), ".config.json"))

        # Path-like objects
        self.assertTrue(is_valid_multipart_suffix(Path("path/to/data.tar.gz"), valid_set))
        self.assertFalse(is_valid_multipart_suffix(Path("path/to/image.jpeg"), valid_set))

        # Suffix is a substring of a valid one
        self.assertFalse(is_valid_multipart_suffix("archive.tar", valid_set)) # ".tar" is not ".tar.gz"
        self.assertTrue(is_valid_multipart_suffix("myfile.zst", ".zst"))
        self.assertTrue(is_valid_multipart_suffix("myfile.ZST", {".ZST"}))

    def test_is_valid_multipart_suffix_case_sensitive(self):
        # Case-sensitive True
        self.assertFalse(is_valid_multipart_suffix("archive.TAR.GZ", {".tar.gz"}, case_sensitive=True))
        self.assertTrue(is_valid_multipart_suffix("archive.tar.gz", {".tar.gz"}, case_sensitive=True))
        self.assertFalse(is_valid_multipart_suffix("archive.tar.gz", {".TAR.GZ"}, case_sensitive=True))
        self.assertTrue(is_valid_multipart_suffix("archive.TAR.GZ", {".TAR.GZ"}, case_sensitive=True))

        # Case-sensitive False (default behavior)
        self.assertTrue(is_valid_multipart_suffix("archive.TAR.GZ", {".tar.gz"}, case_sensitive=False))
        self.assertTrue(is_valid_multipart_suffix("archive.TAR.GZ", {".tar.gz"})) # Default
        self.assertTrue(is_valid_multipart_suffix("archive.tar.gz", {".TAR.GZ"}, case_sensitive=False))
        self.assertTrue(is_valid_multipart_suffix("archive.tar.gz", {".TAR.GZ"})) # Default

        # Single string valid_suffix
        self.assertFalse(is_valid_multipart_suffix("archive.TAR.GZ", ".tar.gz", case_sensitive=True))
        self.assertTrue(is_valid_multipart_suffix("archive.tar.gz", ".tar.gz", case_sensitive=True))
        self.assertTrue(is_valid_multipart_suffix("archive.TAR.GZ", ".tar.gz", case_sensitive=False))
        self.assertTrue(is_valid_multipart_suffix("archive.TAR.GZ", ".tar.gz")) # Default

    def test_is_valid_multipart_suffix_regex(self):
        # Basic regex
        self.assertTrue(is_valid_multipart_suffix("file.123.zip", {r"\.[0-9]+\.zip"}))
        self.assertTrue(is_valid_multipart_suffix("file.123.zip", r"\.[0-9]+\.zip"))
        self.assertTrue(is_valid_multipart_suffix("file.v1.tar.gz", {r"\.v\d+\.tar\.gz"}))
        self.assertFalse(is_valid_multipart_suffix("file.vA.tar.gz", {r"\.v\d+\.tar\.gz"}))

        # Regex with case_sensitive = True
        self.assertFalse(is_valid_multipart_suffix("file.ABC.zip", {r"\.[a-z]+\.zip"}, case_sensitive=True))
        self.assertTrue(is_valid_multipart_suffix("file.abc.zip", {r"\.[a-z]+\.zip"}, case_sensitive=True))
        self.assertTrue(is_valid_multipart_suffix("file.ABC.zip", {r"\.[A-Z]+\.zip"}, case_sensitive=True))
        self.assertFalse(is_valid_multipart_suffix("file.abc.zip", {r"\.[A-Z]+\.zip"}, case_sensitive=True))

        # Regex with case_sensitive = False (default)
        self.assertTrue(is_valid_multipart_suffix("file.ABC.zip", {r"\.[a-z]+\.zip"}, case_sensitive=False))
        self.assertTrue(is_valid_multipart_suffix("file.ABC.zip", {r"\.[a-z]+\.zip"})) # Default
        self.assertTrue(is_valid_multipart_suffix("file.abc.zip", {r"\.[A-Z]+\.zip"}, case_sensitive=False))
        self.assertTrue(is_valid_multipart_suffix("file.abc.zip", {r"\.[A-Z]+\.zip"})) # Default

        # Non-matching regex
        self.assertFalse(is_valid_multipart_suffix("file.txt", {r"\.tar\.gz$"}))
        self.assertFalse(is_valid_multipart_suffix("file.tar.gz", {r"^\.zip$"}))

        # Invalid regex pattern (should be treated as literal string)
        # `re.compile("*.gz")` would raise an error (nothing to repeat for *)
        # The function `is_valid_multipart_suffix` catches re.error and treats it as a string.
        self.assertFalse(is_valid_multipart_suffix("file.tar.gz", {"*.gz"})) # Not a regex match, not a string match for suffix ".gz"
        # For filename "*.gz", get_full_suffix("*.gz") is ".gz".
        # {"*.gz"} is treated as a literal string because "*.gz" is not a valid regex.
        # So, is_valid_multipart_suffix compares ".gz" (from filename) with "*.gz" (valid_suffix literal). They are not equal.
        self.assertFalse(is_valid_multipart_suffix("*.gz", {"*.gz"}))
        self.assertFalse(is_valid_multipart_suffix("file.gz", {"*.gz"})) # Suffix is ".gz", doesn't match "*.gz"

        # Test with a mix of regex and string suffixes
        valid_mix = {r"\.v\d+\.zip", ".tar.gz", ".data"}
        self.assertTrue(is_valid_multipart_suffix("backup.v123.zip", valid_mix))
        self.assertTrue(is_valid_multipart_suffix("archive.tar.gz", valid_mix))
        self.assertTrue(is_valid_multipart_suffix("my.data", valid_mix))
        self.assertFalse(is_valid_multipart_suffix("my.vABC.zip", valid_mix, case_sensitive=True))
        self.assertFalse(is_valid_multipart_suffix("my.vABC.zip", valid_mix, case_sensitive=False)) # Regex \d+ does not match ABC

        # Ensure fullmatch is used (implicitly by checking start/end)
        self.assertTrue(is_valid_multipart_suffix("file.log", {r"\.log"}))
        self.assertFalse(is_valid_multipart_suffix("file.log.txt", {r"\.log"}))
        self.assertTrue(is_valid_multipart_suffix("file.log.txt", {r"\.log\.txt"}))
        self.assertTrue(is_valid_multipart_suffix("file.log", {r".*\.log"})) # More flexible regex

    def test_is_valid_multipart_suffix_strict(self):
        # Test strict mode with compound filenames
        # Strict mode checks if filename ends with suffix, not just complete suffix after first dot
        
        # Test the main use case from the user
        self.assertTrue(is_valid_multipart_suffix("my.project.bom.cdx.json", {".cdx.json"}, strict=True))
        self.assertFalse(is_valid_multipart_suffix("my.project.bom.cdx.json", {".cdx.json"}, strict=False))
        
        # More strict mode tests with multipart suffixes
        self.assertTrue(is_valid_multipart_suffix("my.project.tar.gz", {".tar.gz"}, strict=True))
        self.assertTrue(is_valid_multipart_suffix("my.project.tar.gz", ".tar.gz", strict=True))
        self.assertTrue(is_valid_multipart_suffix("my.project.tar.gz", {".project.tar.gz"}, strict=False))  # In non-strict mode, full suffix matches
        
        # Strict mode with single-part suffixes
        self.assertTrue(is_valid_multipart_suffix("my.project.json", {".json"}, strict=True))
        self.assertTrue(is_valid_multipart_suffix("my.project.json", ".json", strict=True))
        self.assertFalse(is_valid_multipart_suffix("my.project.json", {".json"}, strict=False))
        
        # Strict mode with case sensitivity
        self.assertTrue(is_valid_multipart_suffix("my.project.CDX.JSON", {".cdx.json"}, strict=True, case_sensitive=False))
        self.assertFalse(is_valid_multipart_suffix("my.project.CDX.JSON", {".cdx.json"}, strict=True, case_sensitive=True))
        self.assertTrue(is_valid_multipart_suffix("my.project.CDX.JSON", {".CDX.JSON"}, strict=True, case_sensitive=True))
        
        # Strict mode with multiple valid suffixes
        valid_suffixes = {".cdx.json", ".tar.gz", ".zip"}
        self.assertTrue(is_valid_multipart_suffix("my.project.bom.cdx.json", valid_suffixes, strict=True))
        self.assertTrue(is_valid_multipart_suffix("archive.backup.tar.gz", valid_suffixes, strict=True))
        self.assertTrue(is_valid_multipart_suffix("data.backup.zip", valid_suffixes, strict=True))
        self.assertFalse(is_valid_multipart_suffix("my.project.xml", valid_suffixes, strict=True))
        
        # Strict mode with Path objects
        self.assertTrue(is_valid_multipart_suffix(Path("my.project.bom.cdx.json"), {".cdx.json"}, strict=True))
        self.assertTrue(is_valid_multipart_suffix(Path("path/to/my.project.bom.cdx.json"), {".cdx.json"}, strict=True))
        
        # Edge cases in strict mode
        self.assertTrue(is_valid_multipart_suffix(".config.json", {".json"}, strict=True))
        self.assertTrue(is_valid_multipart_suffix(".config.json", {".config.json"}, strict=True))
        self.assertTrue(is_valid_multipart_suffix(".config.json", {".config.json"}, strict=False))  # In non-strict mode, full suffix matches
        
        # Test that non-matching suffixes still fail in strict mode
        self.assertFalse(is_valid_multipart_suffix("my.project.bom.cdx.json", {".xml"}, strict=True))
        self.assertFalse(is_valid_multipart_suffix("my.project.bom.cdx.json", {".bom.cdx.json"}, strict=False))
        
        # Test regex in strict mode
        self.assertTrue(is_valid_multipart_suffix("file.v123.tar.gz", {r"\.tar\.gz"}, strict=True))
        self.assertTrue(is_valid_multipart_suffix("file.v123.tar.gz", {r".*\.tar\.gz"}, strict=True))
        self.assertFalse(is_valid_multipart_suffix("file.v123.tar.gz", {r"^\.tar\.gz"}, strict=True))
        
        # Complex regex patterns in strict mode
        self.assertTrue(is_valid_multipart_suffix("my.project.v2.cdx.json", {r"\.cdx\.json"}, strict=True))
        self.assertTrue(is_valid_multipart_suffix("my.project.v2.cdx.json", {r"\.v\d+\.cdx\.json"}, strict=True))
        self.assertFalse(is_valid_multipart_suffix("my.project.vA.cdx.json", {r"\.v\d+\.cdx\.json"}, strict=True))

if __name__ == '__main__':
    unittest.main()
