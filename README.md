# NutriWise AI – Intelligent Nutrition & Personalized Diet Agent

A beginner-friendly Streamlit application with one nutrition agent. Python
calculates BMI; all generated nutrition answers and estimates come from the
IBM Granite model configured in IBM watsonx.ai. The project does not use
another AI provider or generate mock AI responses.

## Files

- `app.py` builds the green-and-white dashboard, profile form and nutrition pages.
- `nutrition_agent.py` defines the single reusable agent.
- `ibm_config.py` loads credentials, builds the official IBM SDK client and tests connectivity.
- `requirements.txt` lists the Python packages.
- `.env` holds local credentials; it is excluded from Git.
- `.env.example` shows the required environment variable names.
- `Dockerfile` and `.dockerignore` prepare a container image for IBM Cloud Code Engine.

## Run locally in VS Code

1. Install Python 3.10 or newer and open the `NutriWise_AI` folder in VS Code.
2. Open a terminal in that folder and create a virtual environment:

   **Windows PowerShell**

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation, use `.\.venv\Scripts\python.exe` and
   `.\.venv\Scripts\streamlit.exe` in the commands below instead.

3. Install the packages:

   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

4. In IBM watsonx.ai, create or choose a project, make an IBM Cloud API key,
   and select an IBM Granite model enabled in your region. Copy `.env.example`
   to `.env` (or edit the supplied `.env`) and enter:
   - `WATSONX_API_KEY`: your IBM Cloud API key.
   - `WATSONX_PROJECT_ID`: the watsonx.ai project ID.
   - `WATSONX_URL`: the regional endpoint, for example
     `https://us-south.ml.cloud.ibm.com`.
   - `WATSONX_MODEL_ID`: the Granite model ID available to your project.

   Keep `.env` private. Restart the app after changing these settings.

5. Test connectivity with one real, short Granite generation:

   ```powershell
   python ibm_config.py
   ```

   The command prints IBM's response on success and a clear setup or SDK error
   on failure. Check that the URL, project, model access, API key and network
   access are correct if it fails.

6. Start the application:

   ```powershell
   streamlit run app.py
   ```

7. In the browser, save a profile, then use the pages in the sidebar. AI
   features require working IBM credentials and incur usage in your IBM
   watsonx.ai account.

## Deploy to IBM Cloud Code Engine

1. Install and log in to the IBM Cloud CLI, its Code Engine plugin, and the
   Container Registry plugin. Create/select a Code Engine project and a
   Container Registry namespace in a compatible region.
2. Build and push the image to IBM Container Registry. Replace the registry
   region and namespace with your own:

   ```powershell
   ibmcloud cr login
   docker build -t us.icr.io/YOUR_NAMESPACE/nutriwise-ai:1.0 .
   docker push us.icr.io/YOUR_NAMESPACE/nutriwise-ai:1.0
   ```

3. Create a Code Engine secret containing the four environment variables.
   Do not put credentials in the Docker image or source control. Use the
   Code Engine console's **Secrets** page or the CLI `ibmcloud ce secret
   create` command, and mark the secret as an environment-variable secret.
4. Create the application using the image you pushed. In the Code Engine
   console, choose **Application**, select the image, then add the four
   environment variables from the secret. Set the listening port to `8080`.
   Alternatively, use `ibmcloud ce app create --help` for the options supported
   by your installed CLI version and provide the secret as environment values.
5. Wait for the application to become ready, then open its application URL.
   Code Engine supplies the `PORT` environment variable; the included
   container command binds Streamlit to that port.

BMI is a screening measure, not a diagnosis; adult BMI categories are not
applied in this app to people under 20. AI-generated responses are general
education and are not a replacement for individualized medical care.
