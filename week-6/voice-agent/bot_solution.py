"""Week 6 - Day 3: the campus helper, live, in Pipecat.

The finished bot: every blank filled. Run:
    uv run bot_solution.py            (or: python bot_solution.py)
and open http://localhost:7860/client in Chrome. Wear headphones.
"""
import os
import uuid

from dotenv import load_dotenv
from langgraph.types import Command
from loguru import logger
from pipecat.audio.turn.smart_turn.local_smart_turn_v3 import LocalSmartTurnAnalyzerV3
from pipecat.frames.frames import (LLMContextFrame, LLMFullResponseEndFrame, LLMFullResponseStartFrame,
                                   LLMTextFrame, TTSSpeakFrame)
from pipecat.observers.loggers.metrics_log_observer import MetricsLogObserver
from pipecat.observers.user_bot_latency_observer import UserBotLatencyObserver
from pipecat.pipeline.pipeline import Pipeline
from pipecat.pipeline.worker import PipelineWorker
from pipecat.processors.aggregators.llm_context import LLMContext
from pipecat.processors.aggregators.llm_response_universal import LLMContextAggregatorPair, LLMUserAggregatorParams
from pipecat.processors.frame_processor import FrameProcessor
from pipecat.runner.types import RunnerArguments
from pipecat.runner.utils import create_transport
from pipecat.services.deepgram.stt import DeepgramSTTService
from pipecat.services.deepgram.tts import DeepgramTTSService
from pipecat.turns.user_stop import SpeechTimeoutUserTurnStopStrategy, TurnAnalyzerUserTurnStopStrategy
from pipecat.turns.user_turn_strategies import UserTurnStrategies
from pipecat.workers.runner import WorkerRunner

from campus import KEYTERMS, clean_ids, make_agent, parse_yes_no

load_dotenv(override=True)


class CampusAgent(FrameProcessor):
    """The LangChain campus helper as one step of the pipeline: the conversation comes in, spoken words go out.

    Pipecat's own LLM services do the same job for a bare model. Ours wraps the agent you built in Weeks 4 and 5,
    tools and all, so the brain stays LangChain and Pipecat does the ears, the mouth and the turn-taking.
    """

    def __init__(self, agent=None):
        super().__init__()
        self.agent = agent or make_agent()
        self.paused = None                     # the thread id of a payment waiting for a spoken yes or no

    def can_generate_metrics(self):
        return True                            # so the logs show this step's time to first byte, like the services

    async def process_frame(self, frame, direction):
        await super().process_frame(frame, direction)
        if isinstance(frame, LLMContextFrame) and not frame.speculation:     # the user's turn has ended: answer it
            await self.reply(frame.context.get_messages())
        else:
            await self.push_frame(frame, direction)                          # every other frame passes straight through

    async def reply(self, messages):
        # TODO 5: voice-safe ids. Fill the 1 blank.
        # What: the conversation so far, as LangChain messages, with every id the ears split up ("S 101") put back together.
        # Why:  to check_loans(), "S 101" is not a student. Fix it in code, before the agent sees it.
        # How:  keep the user and assistant turns; clean_ids() (in campus.py) rewrites the user's words.
        history = [{"role": m["role"], "content": clean_ids(m["content"]) if m["role"] == "user" else m["content"]}
                   for m in messages if m.get("role") in ("user", "assistant") and isinstance(m.get("content"), str)]

        if self.paused:                                                      # we just asked "shall I pay ...?"
            # TODO 6: a spoken yes before money moves. Fill the 3 blanks.
            # What: turn the student's answer into a decision for the paused run (Week 5, Day 4), and resume it.
            # Why:  only a clear yes pays. "No", "wait", or anything else is a reject, and the model hears what they said.
            # How:  parse_yes_no() returns "yes", "no" or "unclear"; the decision types are approve and reject.
            said = history[-1]["content"] if history else ""
            if parse_yes_no(said) == "yes":
                decision = {"type": "approve"}
            else:
                decision = {"type": "reject", "message": f"The student did not say yes. They said: {said}"}
            thread, self.paused = self.paused, None
            run = Command(resume={"decisions": [decision]})
        else:
            thread = uuid.uuid4().hex[:8]                                    # a fresh thread per turn: Pipecat keeps the history
            run = {"messages": history}
        config = {"configurable": {"thread_id": thread}}

        # TODO 3: stream the agent's words to the mouth. Fill the 2 blanks.
        # What: run the agent, and push each piece of its answer on as soon as the model writes it.
        # Why:  the TTS starts on the first sentence while the model is still writing the rest (Day 2).
        # How:  stream_mode="messages" yields (piece, metadata). Only the "model" node writes the answer;
        #       the "tools" node's results are not for the student's ears.
        await self.push_frame(LLMFullResponseStartFrame())
        await self.start_ttfb_metrics()
        async for piece, meta in self.agent.astream(run, config, stream_mode="messages"):
            if meta.get("langgraph_node") == "model" and piece.text:
                await self.stop_ttfb_metrics()
                await self.push_frame(LLMTextFrame(piece.text))

        state = await self.agent.aget_state(config)
        if state.interrupts:                                                 # the agent wants to pay: ask out loud first
            args = state.interrupts[0].value["action_requests"][0]["args"]
            self.paused = thread
            await self.push_frame(LLMTextFrame(f" Shall I pay {args['amount']} rupees for the {args['item']} "
                                               f"from {args['student_id']}'s wallet? Please say yes or no."))
        await self.push_frame(LLMFullResponseEndFrame())


async def bot(runner_args: RunnerArguments):
    """Called by the Pipecat runner each time a browser connects."""
    transport = await create_transport(runner_args)      # the browser's microphone in, its speaker out (WebRTC)

    # TODO 2: the ears and the mouth. Fill the 3 blanks.
    # What: Deepgram speech to text (streaming this time, over a websocket) and Aura-2 text to speech.
    # Why:  the same models as Days 1 and 2; Pipecat keeps both connections open and feeds them audio as it arrives.
    # How:  the model "nova-3-general", the KEYTERMS list from campus.py, and a voice such as "aura-2-thalia-en".
    stt = DeepgramSTTService(api_key=os.environ["DEEPGRAM_API_KEY"],
                             settings=DeepgramSTTService.Settings(model="nova-3-general", keyterm=KEYTERMS, smart_format=True))
    tts = DeepgramTTSService(api_key=os.environ["DEEPGRAM_API_KEY"],
                             settings=DeepgramTTSService.Settings(voice="aura-2-thalia-en"))

    # TODO 4: when has the student finished? Fill the 1 blank.
    # What: the end-of-turn rule. Silero VAD hears speech start and stop; Smart Turn, a small local model,
    #       listens to the last few seconds and decides if the sentence is finished.
    # Why:  Day 2: a silence timer cuts "My exam is on Thursday, I think..." in half. Smart Turn hears the "I think".
    # How:  TurnAnalyzerUserTurnStopStrategy(turn_analyzer=LocalSmartTurnAnalyzerV3()).
    #       To feel the difference, swap in Day 2's timer:  SpeechTimeoutUserTurnStopStrategy(user_speech_timeout=0.3)
    turns = UserTurnStrategies(stop=[TurnAnalyzerUserTurnStopStrategy(turn_analyzer=LocalSmartTurnAnalyzerV3())])

    context = LLMContext()                                # the conversation: user and assistant turns
    user_aggregator, assistant_aggregator = LLMContextAggregatorPair(
        context, user_params=LLMUserAggregatorParams(user_turn_strategies=turns))

    # TODO 1: the pipeline. Fill the 3 blanks.
    # What: the order frames flow in: audio in -> text -> a finished user turn -> the answer -> audio out.
    # Why:  each step only talks to its neighbours. The assistant aggregator sits AFTER the speaker, so the history
    #       keeps only the words the student actually heard: if they interrupt, the rest is never added.
    # How:  user_aggregator collects the user's turn; CampusAgent() answers it; assistant_aggregator records the reply.
    pipeline = Pipeline([
        transport.input(),           # audio from the browser
        stt,                         # ears
        user_aggregator,           # the user's turn, added to the context
        CampusAgent(),             # brain: our LangChain agent
        tts,                         # mouth
        transport.output(),          # audio to the browser (stops at once when the student interrupts)
        assistant_aggregator,      # what was actually said, added to the context
    ])

    # Metrics: every service logs its time to first byte; the latency observer logs voice-to-voice time.
    latency = UserBotLatencyObserver()
    worker = PipelineWorker(pipeline, observers=[MetricsLogObserver(), latency])
    runner = WorkerRunner(handle_sigint=runner_args.handle_sigint)
    await runner.add_workers(worker)

    @latency.event_handler("on_latency_measured")
    async def on_latency(observer, seconds):
        logger.info(f"VOICE-TO-VOICE: {seconds:.2f} s from the end of your turn to the first sound")

    @worker.rtvi.event_handler("on_client_ready")
    async def on_client_ready(rtvi):
        await worker.queue_frames([TTSSpeakFrame("Hi, I am the Himal College helper. Ask me about exams, fees or the library.")])

    @transport.event_handler("on_client_disconnected")
    async def on_client_disconnected(transport, client):
        await runner.cancel()

    await runner.run()


if __name__ == "__main__":
    blanks = open(__file__).read().count("_" * 3)
    if blanks:
        logger.warning(f"{blanks} blank(s) still empty in {os.path.basename(__file__)}: fill them, or the bot fails when you connect")
    from pipecat.runner.run import main
    main()
