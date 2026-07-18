import logging
from src.agent.capability import MatchingCapability
from src.main import AgentWorker
from src.agent.capability_worker import CapabilityWorker

logger = logging.getLogger(__name__)

class FormFillerCapability(MatchingCapability):
    worker: AgentWorker = None
    capability_worker: CapabilityWorker = None

    #{{register capability}}
    def call(self, worker: AgentWorker):
        self.worker = worker
        self.capability_worker = CapabilityWorker(self)
        self.worker.session_tasks.create(self.run())

    async def run(self):
        try:
            # 1. Ask questions via Voice (Runs in Cloud)
            await self.capability_worker.speak("I am ready to fill the form. What is your full name?")
            name = await self.capability_worker.user_response()
            
            await self.capability_worker.speak(f"Got it, {name}. What is your hackathon project idea?")
            idea = await self.capability_worker.user_response()
            
            await self.capability_worker.speak("Perfect. I am sending the command to open your local browser and submit the data now. Watch your screen!")
            
            # 2. Trigger the local browser automation script on your laptop!
            # We wrap the variables in quotes to pass them safely
            command = f'python local_runner.py "{name}" "{idea}"'
            
            # This is the magic SDK command that connects the cloud to your local computer
            await self.capability_worker.exec_local_command(command)

        except Exception as e:
            logger.error(f"Error: {e}")
            await self.capability_worker.speak("Sorry, something went wrong.")
        finally:
            self.capability_worker.resume_normal_flow()
