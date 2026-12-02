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
* **Date:** YYYY-MM-DD
* **Summary:** making changes to prepare the app for containerisation
* **Challenges & Solutions:** before my current database was b eing saved inside the container which can get deleted 
---

## Milestone 7: [Name of Milestone]
* **Date:** YYYY-MM-DD
* **Summary:** Briefly describe what you built, fixed, or configured.
* **Challenges & Solutions:** Note any roadblocks you ran into and how you resolved them.
