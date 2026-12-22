# Assignment 3: steps for LibraryApp

📸 = screenshot for the report. Replace `<EC2-IP>` with your current public IP.

## 1. Add the files to your repo (laptop)
Copy these into your existing `libraryapp` folder (the one linked to GitHub), keeping the subfolder:

- `Jenkinsfile.assignment3` (new)
- `.flake8` (new)
- `functional-tests/Dockerfile.assignment3` (new)
- `functional-tests/conftest.py` (replaces the old one; your lab setup still works with it)

In `Jenkinsfile.assignment3`, change `CHANGE_ME@gmail.com` to your email. Don't push yet.

## 2. Start EC2 and free up memory
1. Start the instance and note its public IP. It has probably changed.
2. In the EC2 terminal, stop the lab's Kubernetes cluster, which uses up to 6 GB of memory:
   ```bash
   sudo su - jenkins -s /bin/bash
   pkill -f "kubectl port-forward"
   minikube stop
   exit
   df -h /        # keep at least 6 GB free
   ```
3. Open `http://<EC2-IP>:8080` → Manage Jenkins → System → **Jenkins URL** → set the new IP → Save.
   The link in the email uses this value.
4. GitHub → repo → Settings → Webhooks → set the Payload URL to `http://<EC2-IP>:8080/github-webhook/`. 📸

## 3. Set up email in Jenkins
1. Google account → Security → turn on 2-Step Verification → create an **App password** for Jenkins.
2. Jenkins → Manage Jenkins → Plugins → Installed: check that **Email Extension** is there. 📸
3. Manage Jenkins → Credentials → Global → Add: *Username with password*. Username = your Gmail address,
   password = the app password.
4. Manage Jenkins → System → **Extended E-mail Notification**: 📸
   - SMTP server `smtp.gmail.com`, port `465`
   - Advanced → choose the credential, tick **Use SSL**
   - Default Content Type: HTML
5. On the same page, set **System Admin e-mail address** (under Jenkins Location) to your Gmail → Save.

## 4. Create the job
1. Open the old `libraryapp-pipeline` job → **Disable Project**. Otherwise each push also starts the lab pipeline.
2. New Item → `libraryapp-assignment3` → Pipeline. 📸
   - Tick **GitHub hook trigger for GITScm polling**
   - Pipeline script from SCM → Git → your repo URL → branch `*/main`
   - Script Path: `Jenkinsfile.assignment3`
3. On your laptop:
   ```bash
   git add .flake8 Jenkinsfile.assignment3 functional-tests/Dockerfile.assignment3 functional-tests/conftest.py
   git commit -m "Assignment 3: lint, container deployment, Selenium image, email"
   git push
   ```
4. Click **Build Now** once. The webhook only works after a first build. The first run is slower because it downloads Chromium.

## 5. Take screenshots of the successful build
- 📸 Stage View, all green
- 📸 Console: flake8 result, "build OK" lines, `docker compose ps`, the books table from PostgreSQL, `6 passed`
- 📸 `http://<EC2-IP>:5000` with a book borrowed
- 📸 Build page: `report.xml` and `lint-report.txt` under Build Artifacts, and the Test Result page
- 📸 The email, showing build number, status, URL and the attached `report.xml`

## 6. Webhook and failed build
1. In `functional-tests/test_ui.py`, change `"LibraryApp v" in` to `"LibraryApp v99" in`, commit and push.
2. 📸 Build page showing **Started by GitHub push**, the red Selenium stage, and the **FAILURE** email with `report.xml`.
3. Change it back, commit and push. 📸 The build is green again.

Then **stop the EC2 instance**.

## If something fails
| Problem | Fix |
|---|---|
| `port is already allocated` or the app isn't reachable | Repeat step 2.2; something still uses port 5000 |
| No email | Read the end of the console output. `535` means a wrong app password |
| Push doesn't start a build | Webhooks → Recent Deliveries. Check the IP and the ending `/` |
| `no space left on device` | `docker image prune -a` (deletes unused images) |
