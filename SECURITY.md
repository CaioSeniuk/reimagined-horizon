# Security

[Português](SECURITY.pt-BR.md)

You should not have to trust us. Check the script before running it:

1. **Download, read, then run**, instead of piping it straight into Python:

   ```bash
   curl -fsSLO https://raw.githubusercontent.com/CaioSeniuk/reimagined-horizon/v1.0.0/convert.py
   less convert.py
   python3 convert.py
   ```

2. **Compare the result with the official pack.** From a clone, this lists every edited file and new name, and
   fails if an image, sound or any other non-text content is not from the official pack:

   ```bash
   python3 convert.py -o converted.zip
   python3 tests/compare_with_official.py converted.zip
   ```

3. **Look at the public checks.** [GitHub Actions](https://github.com/CaioSeniuk/reimagined-horizon/actions/workflows/verify.yml)
   runs the tests and this comparison on GitHub's machines on every change and every week. The logs are public.

## What the script does

- Downloads Reimagined from its author's page on Modrinth and stops if its SHA-512 is not the expected one
- Writes one new `.zip`, and never overwrites a file

It uses only Python's standard library. It does not use `sudo`, run other programs, read other files, send data anywhere
or start with the system.

## What this does not prove

No automatic check can prove that software is free of malicious code. The comparison shows that only
text files were edited; it does not review the original Reimagined.

## Report a problem

[Open an issue](https://github.com/CaioSeniuk/reimagined-horizon/issues).
