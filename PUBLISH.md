# Publish to GitHub

1. Obtain group approval and any required course approval. Review LICENSE_NOTICE.md; copy the exact original applicable LICENSE into this folder before publication.
2. Create a NEW public repository called `python-billiards` on your personal GitHub account. Do NOT change the visibility of the professor's private repo. Create the repository empty (no README, license or gitignore).
3. Open Git Bash in this extracted folder. Review staged files before committing.

```bash
git init -b main
git add .
git status
git diff --cached --stat
git commit -m "Release Cue Eight portfolio edition"
git remote add origin https://github.com/YOUR_USERNAME/python-billiards.git
git push -u origin main
```

Replace YOUR_USERNAME with your account. The MP4 is intentionally excluded by .gitignore. Publish it as a release attachment instead and add its URL to the README.

Invite Khalid and Yassine in repository Settings → Collaborators → Add people; they should accept and contribute with their own accounts. Each member may pin the repository or link it from their portfolio. The institutional repository stays private and unchanged. This release snapshot deliberately does not include the original private Git history.
