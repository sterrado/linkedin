LinkedIn Bot
This bot automatically applies for jobs on LinkedIn using the "Easy Apply" filter.

Prerequisites
Python: Ensure Python is installed on your computer. You can download it from python.org.

Visual Studio Code (VS Code): It is recommended to use VS Code for editing the code. You can download it from code.visualstudio.com.

Setup
Download the Bot

Download the zip file containing the bot. Unzip it to your desired location.

Environment Setup

Open the unzipped folder. You should see a venv folder, main.py, and a .env file among others.

Install Dependencies

Open a command prompt or terminal window and navigate to the unzipped folder. Activate the virtual environment with the following command:

Windows:
bash
Copy code
.\venv\Scripts\activate
Mac/Linux:
bash
Copy code
source venv/bin/activate
Once the virtual environment is activated, install the required dependencies by running:

bash
Copy code
pip install -r requirements.txt
Update Credentials

Open the .env file in a text editor (preferably VS Code). Enter your LinkedIn email and password in the respective fields:

env
Copy code
EMAIL=your_email@example.com
PASSWORD=your_password
Update Job Preferences

Open main.py in VS Code. Find the section where keywords and location are defined. Update these values to match your job search preferences:

python
Copy code
keywords = "Software Developer"
location = "San Francisco, CA"
Running the Bot
After setting up the environment and updating your credentials and job preferences, you can run the bot by executing the following command in the terminal:

bash
Copy code
python main.py
The bot will start applying to jobs on LinkedIn using the "Easy Apply" filter based on the specified keywords and location.

Notes
Ensure that you have a stable internet connection while running the bot.
Be mindful of LinkedIn's usage policies to avoid account restrictions.
If you encounter any issues or have any questions, feel free to reach out for support.