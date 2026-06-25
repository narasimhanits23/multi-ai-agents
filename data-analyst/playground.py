from phi.playground import Playground, serve_playground_app
from agents.orchestrator_agent import orchestrator_agent
import os
from dotenv import load_dotenv
import phi
load_dotenv('.env')  # Load environment variables from .env file
# Set the API key for phi
phi.api=os.getenv("PHI_API_KEY")

# ==== 🎮 Create the playground ====

app=Playground(agents=[orchestrator_agent]).get_app()

# ==== 🚀 Serve the app ====

if __name__=="__main__":
    serve_playground_app("playground:app",reload=True)
