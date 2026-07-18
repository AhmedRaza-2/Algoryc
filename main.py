import logging
import json
import base64
import asyncio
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
            command_start = "python local_runner.py start"
            asyncio.create_task(self.capability_worker.exec_local_command(command_start))
            
            # Removed the 2-second waiting delay here so the agent speaks immediately
            await self.capability_worker.speak("Form opened. What details should I enter?")
            
            user_details = await self.capability_worker.user_response()
            if not user_details or len(user_details.strip()) < 2:
                await self.capability_worker.speak("I didn't catch that. Leaving the form open.")
                return
            
            # Made the prompt shorter to slightly speed up the LLM
            system_prompt = "Extract details into strict JSON. Keys: 'name', 'idea', 'priority'. Output ONLY valid JSON."
            
            llm_response = self.capability_worker.text_to_text_response(
                user_details, [], system_prompt
            )
            
            json_str = llm_response.replace('```json', '').replace('```', '').strip()
            try:
                data_dict = json.loads(json_str)
            except:
                data_dict = {"raw_input": user_details}
                
            final_payload = json.dumps(data_dict)
            encoded_payload = base64.b64encode(final_payload.encode('utf-8')).decode('utf-8')
            
            command_write = f"python local_runner.py write_data {encoded_payload}"
            await self.capability_worker.exec_local_command(command_write)

            await self.capability_worker.speak("Form submitted successfully.")

        except Exception as e:
            logger.error(f"Error: {e}")
            await self.capability_worker.speak("Error occurred.")
        finally:
            self.capability_worker.resume_normal_flow()
