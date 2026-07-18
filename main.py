import logging
import json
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
            await self.capability_worker.speak("I am your Agentic Web Copilot. What details should I fill into the form?")
            user_details = await self.capability_worker.user_response()
            
            await self.capability_worker.speak("Processing data...")
            
            # The LLM now ONLY has to worry about extracting your form data cleanly.
            system_prompt = """
            Extract all the personal, business, or project details the user provided and output them as a strict JSON dictionary.
            Keep keys simple like 'name', 'email', 'phone', 'address'.
            Output ONLY valid JSON and nothing else. No markdown wrapping.
            """
            
            llm_response = self.capability_worker.text_to_text_response(
                user_details,
                [],
                system_prompt
            )
            
            json_str = llm_response.replace('```json', '').replace('```', '').strip()
            
            try:
                data_dict = json.loads(json_str)
            except:
                data_dict = {"raw_input": user_details}
                
            # 🔥 HARDCODED TARGET FORM FOR HACKATHON DEMO 🔥
            # I changed it from /build/ to form.jotform.com so it's the actual fillable form!
            payload = {
                "url": "https://form.jotform.com/261981976123466",
                "data": data_dict
            }
            final_payload = json.dumps(payload)
            
            await self.capability_worker.speak("Data extracted. Launching browser to fill the form autonomously.")
            
            command = f"python local_runner.py '{final_payload}'"
            await self.capability_worker.exec_local_command(command)

        except Exception as e:
            logger.error(f"Error: {e}")
            await self.capability_worker.speak("Sorry, something went wrong.")
        finally:
            self.capability_worker.resume_normal_flow()
