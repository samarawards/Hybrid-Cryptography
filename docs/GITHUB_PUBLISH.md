# Publishing the Local Repository to GitHub

The source package is already initialized as a local Git repository and tagged `v1.0.0`. It has no remote URL because the student's GitHub account and repository destination were not supplied.

1. Create an empty repository on GitHub named `secure-file-sharing` (do not initialize it with a README, license, or `.gitignore`).
2. Open PowerShell or a terminal in the extracted `secure_file_sharing` folder.
3. Replace `<YOUR_GITHUB_USERNAME>` in the commands below:

```bash
git remote add origin https://github.com/<YOUR_GITHUB_USERNAME>/secure-file-sharing.git
git push -u origin main
git push origin v1.0.0
```

4. Open the repository URL in a private/incognito browser window or ask a classmate to verify access. If the repository is private, add the lecturer as a collaborator.
5. Copy the GitHub URL into the README and the conference paper, rebuild the PDF, commit the final update, move the `v1.0.0` tag to the new final commit, and push the updated tag:

```bash
git add README.md paper/Secure_File_Sharing_Conference_Paper.pdf
git commit -m "Add final repository URL to submission materials"
git tag -f v1.0.0
git push origin main
git push -f origin v1.0.0
```

Do not upload private keys, real credentials, test users' personal data, or passphrases. `.gitignore` excludes `.pem`, `.key`, `.sfs`, `.env`, and common Python build artifacts.
