import asyncio
from dotenv import load_dotenv
from backend.workflows.iterative_workflow import IterativeWorkflow

# Mock some components to avoid real API calls if key is missing,
# but here we want to test if it CAN run if configured.
load_dotenv()


async def test_workflow():
    print("Initializing IterativeWorkflow...")
    workflow = IterativeWorkflow(max_iterations=2)

    print("Running workflow (mocking LLM calls if needed or using real ones)...")
    # Note: IterativeWorkflow uses BaseAgent which uses gemini_client.py
    # If GEMINI_API_KEY is not set, it might fail or use a mock if we implemented one.
    # For testing 'functionality', we check if it compiles and the structure is sound.

    try:
        # Just compile and check graph first
        workflow.compile()
        print("Workflow compiled successfully.")

        # In a real test environment without keys, we'd mock the LLM.
        # Here we just verify the build process.
        print("Workflow structure:")
        for node_name in workflow.nodes:
            print(f" - Node: {node_name}")

    except Exception as e:
        print(f"Workflow test failed: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(test_workflow())
