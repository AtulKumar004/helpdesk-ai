import os

from dotenv import load_dotenv

# Load env vars BEFORE importing Langfuse so the client picks up
# LANGFUSE_PUBLIC_KEY / LANGFUSE_SECRET_KEY / LANGFUSE_BASE_URL.
load_dotenv()

from langchain_anthropic import ChatAnthropic
from langfuse import Langfuse, observe, propagate_attributes
from langfuse.langchain import CallbackHandler
from langfuse.span_filter import is_default_export_span

# The Anthropic SDK emits its own OpenTelemetry span for every request. The
# LangChain CallbackHandler already records that call as a generation (with
# readable messages), so drop the SDK's span to avoid a duplicate generation
# that would double-count tokens and cost.
_DUPLICATE_LLM_SCOPES = {"com.anthropic.sdk.python"}

langfuse = Langfuse(
    should_export_span=lambda span: (
        is_default_export_span(span)
        and not (
            span.instrumentation_scope is not None
            and span.instrumentation_scope.name in _DUPLICATE_LLM_SCOPES
        )
    )
)

model = ChatAnthropic(model=os.environ["CHEAP_MODEL"])


@observe(name="answer-question", capture_input=False, capture_output=False)
def answer_question(question: str) -> str:
    # Set trace input/output explicitly so only the user-facing question and
    # answer show up at the trace level (not raw function args).
    langfuse.update_current_span(input=question)

    with propagate_attributes(
        trace_name="answer-question",
        tags=["hello-llm"],
    ):
        # The handler nests the LangChain generation (model, tokens, cost)
        # under the active "answer-question" observation.
        langfuse_handler = CallbackHandler()
        response = model.invoke(
            question,
            config={"callbacks": [langfuse_handler], "run_name": "generate-answer"},
        )

    answer = response.text
    langfuse.update_current_span(output=answer)
    return answer


if __name__ == "__main__":
    try:
        print(answer_question("Explain me what is RAG what its disadvantages and advantages , if i explain in one sentance what is RAG , how it should be ?"))
    finally:
        # Short-lived script: flush queued events before exit.
        langfuse.shutdown()
