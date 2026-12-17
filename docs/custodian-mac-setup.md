# Sai's Mac: ADI prospective archive custody

Only Sai should control the private key. Never share the private key, passphrase, decrypted archive, raw records, individual predictions or reviewer responses in chat, email or GitHub.

1. Install GnuPG from a trusted source (if Homebrew is already installed, `brew install gnupg`). Check `gpg --version` on the Mac.
2. Create a dedicated encryption-capable key interactively with `gpg --full-generate-key`. Choose an encryption-capable signing/encryption key, a secure distinct passphrase and suitable expiry extending through the prospective follow-up. Use actual owner info; securely back up the private key to an encrypted, access-controlled offline location. Independently test the backup restore while preserving custody. Do not post it online.
3. Run `gpg --list-keys --fingerprint` and identify the new key's full uppercase primary fingerprint (copy without spaces). Substitute it for YOUR_FINGERPRINT in the commands below. Export ONLY the public key:

   ```sh
   gpg --armor --export YOUR_FINGERPRINT > adi-archive-public.asc
   ```

4. Test an encryption/decryption round-trip on harmless fixture data:

   ```sh
   printf 'ADI custody test\n' > adi-fixture.txt
   gpg --encrypt --recipient YOUR_FINGERPRINT --output adi-fixture.gpg adi-fixture.txt
   gpg --decrypt --output adi-fixture-restored.txt adi-fixture.gpg
   cmp adi-fixture.txt adi-fixture-restored.txt && echo 'Fixture verified'
   ```

5. In the repository's Settings → Secrets and variables → Actions → Variables, configure the exact public-key ASCII text as `ADI_ARCHIVE_PUBLIC_KEY` and the full primary fingerprint as `ADI_ARCHIVE_FINGERPRINT`. These are public key material only. Verify Actions permissions and storage/backup capacity; the private monthly artifact is retained for seven days. Only then set `ADI_ENABLE_CAPTURE` to `true`. Until done, leave disabled.
6. After a scheduled capture, retrieve its encrypted artifact within seven days. Locate the public commitment in `evidence/prospective/YYYY-MM-DD.json`. Store the encrypted artifact outside the repo with two secure copies. Verify the archive SHA-256 against the public commitment before decrypting. Work in an access-controlled directory on encrypted storage, not a cloud-synced or publicly shared location. Decrypt the exact verified file locally.

   ```sh
   shasum -a 256 capture.tar.gpg
   gpg --decrypt --output capture.tar capture.tar.gpg
   python3 scripts/verify_capture.py \
     --commitment evidence/prospective/YYYY-MM-DD.json \
     --encrypted /private/path/capture.tar.gpg \
     --decrypted /private/path/capture.tar
   ```

   Run the script from the repository root, replacing placeholder paths. The verifier checks encrypted digest, checkpoint and source hashes, prediction hash, dictionaries and the expected TAR member set without extracting any data. Record the verified result and backup/restore test privately. Restrict decrypted plaintext to authorized work and minimize retention in accordance with the approved protocol. Retain the encrypted original and backup.

7. Confirm secure archive retention, public-key fingerprint, restore test success, and date to the project coordinator. These facts—not the key or password—are sufficient for the readiness record. If capture is missed, record that month as missed; never backdate.

Real prospective outcomes cannot be evaluated before each 180-day target horizon plus the 30-day reporting lag.
