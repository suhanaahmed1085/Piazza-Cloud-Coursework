# Development Log

## Milestone 1: [Basic File Layouts]
* **Date:** 2026-11-18
* **Summary:** Today I added the requirements needed for the projects. 
* **Challenges & Solutions:** 

---

## Milestone 2: [Registration]
* **Date:** 2026-11-20
* **Summary:** I attempted to create the registration for the application, this included ensuring that the data was in the right format/ 
* **Challenges & Solutions:** 
Using pydantic to ensure that the data was in the right format for the email/password/username and that the password was stored safely using password hash. 

---

## Milestone 3: [Login]
* **Date:** 2026-11-24
* **Summary:** Created the login part of the backend where you require an email and password
* **Challenges & Solutions:** Login currently returns 500 Internal Server Error as I did not import User from the models.py file so the function stopped before it checked the password. 
Also had issues with auth.py where a brand new email was getting the error that it was already registered, this was because i originally required username but then i removed that requirement from the python file but then had to create a new users table which had no username in it from the old table which did store username. 

---

## Milestone 4: [Posts]
* **Date:** 2026-11-28
* **Summary:** I configured the posts part of the task, adding 
* **Challenges & Solutions:** Got an internal 500 error when developing which i need to explore why it is wrong, problem was that the post function was not able to access the token but login was able to. So I had to change decode_access_token() which now gets the key the same way login does. 

---

## Milestone 5: [Editing Posts]
* **Date:** 2026-11-28
* **Summary:** I added extra features to the post process such as the topics part and the timestamps required. 
* **Challenges & Solutions:** Note any roadblocks you ran into and how you resolved them.

---

## Milestone 6: [Preparing the app]
* **Date:** 2026-12-01
* **Summary:** making changes to prepare the app for containerisation
* **Challenges & Solutions:** before my current database was being saved inside the container which can get deleted 
---

## Milestone 7: [Containerisation ]
* **Date:** 2026-12-02
* **Summary:** Started a container today, I built an image and ran it on the VM with the piazza-data volume, tested it across 3 containers then pushed it to susuxoxo/piazza-api:1.0.0
* **Challenges & Solutions:** An issue was that every time I stopped the VM, I got a new ip address 

## Milestone 8: [Docker]
* **Date:** 2026-12-05
* **Summary:** 
I started with setting up the configuration to keep the JWT secret and database outside of the image using cp .env.example .env for user to replace this with their own values. Then did docker run and published the image onto the docker website mounting the data outside/ 
* **Challenges & Solutions:** Docker only allows one container per name so I had to delete the old container when creating a new one every time. 

## Milestone 9: [Kubernetes]
* **Date:** 2026-12-05
* **Summary:** Using the deployment.yaml and the service.yaml from the lab, I adjusted these so they would be ready for 
* **Challenges & Solutions:** When adding the docker image into the deployment.yaml file, i missed the tag version at the end which means it couldnt find the image as I never pushed a latest tag. 
In the current docker file I had, I also had no user line so the app runs as admin which can cause an error so I had to add that in to the deployment file. I also had to add the JWT secret into the deployment file. 
I struggled with the indentation of the yaml files specifically the deployment and how it needs to be indented. 

## Milestone 10: [Tests]
* **Date:** 2026-12-08
* **Summary:** Creating helper functions to carry out the test functions
* **Challenges & Solutions:** 