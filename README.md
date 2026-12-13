# Cyber Security Base – Project I

## Installation
Create a new folder and clone the repository:

`$ git clone git@github.com:KaEerola/csb-project.git`

Go to the correct folder using cd

Then start up a virtual environment, without it the later commands may not work as intended. 

After that install the requirements from requirements.txt:

`$ pip install -r requirements.txt`

After that run the migrations:

`$ python manage.py migrate`

After that create a superuser for the testing of flaw 2:

`$ python manage.py createsuperuser`

Then start the server using:

`$ python manage.py runserver`

after that the application starts on a port in you computer and you can visit it with using either /polls/ or /admin/

## Flaws (OWASP Top 10, 2021)

1. A01 Broken Access Control
2. A02 Cryptographic Failures
3. A03 Injection
4. A07 Identification and Authentication Failures
5. A09 Security Logging and Monitoring Failures
