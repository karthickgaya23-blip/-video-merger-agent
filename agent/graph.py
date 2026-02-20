from langgraph.graph import StateGraph, END

from agent.state import VideoMergerState
from agent.nodes import (
    scan_files,
    validate_files,
    merge_videos,
    verify_output,
    handle_error,
    handle_success,
)


# ---------------------------------------------------------------------------
# Conditional edge routers
# ---------------------------------------------------------------------------

def route_after_scan(state: VideoMergerState) -> str:
    if state.get("error_message") or not state.get("discovered_files"):
        if not state.get("error_message"):
            # No files found — set a message so handle_error has context
            state["error_message"] = (
                f"No supported video files found in '{state['input_dir']}'. "
                "Supported formats: .mp4, .mov, .avi, .mkv, .webm"
            )
        return "handle_error"
    return "validate_files"


def route_after_validate(state: VideoMergerState) -> str:
    if not state.get("validation_passed", False):
        return "handle_error"
    return "merge_videos"


def route_after_merge(state: VideoMergerState) -> str:
    if not state.get("merge_succeeded", False):
        return "handle_error"
    return "verify_output"


def route_after_verify(state: VideoMergerState) -> str:
    if not state.get("verify_passed", False):
        return "handle_error"
    return "handle_success"


# ---------------------------------------------------------------------------
# Graph assembly
# ---------------------------------------------------------------------------

def build_graph():
    """Build and compile the LangGraph StateGraph for the video merger agent."""
    graph = StateGraph(VideoMergerState)

    # Register all nodes
    graph.add_node("scan_files",     scan_files)
    graph.add_node("validate_files", validate_files)
    graph.add_node("merge_videos",   merge_videos)
    graph.add_node("verify_output",  verify_output)
    graph.add_node("handle_error",   handle_error)
    graph.add_node("handle_success", handle_success)

    # Entry point
    graph.set_entry_point("scan_files")

    # Conditional edges
    graph.add_conditional_edges(
        "scan_files",
        route_after_scan,
        {"validate_files": "validate_files", "handle_error": "handle_error"},
    )
    graph.add_conditional_edges(
        "validate_files",
        route_after_validate,
        {"merge_videos": "merge_videos", "handle_error": "handle_error"},
    )
    graph.add_conditional_edges(
        "merge_videos",
        route_after_merge,
        {"verify_output": "verify_output", "handle_error": "handle_error"},
    )
    graph.add_conditional_edges(
        "verify_output",
        route_after_verify,
        {"handle_success": "handle_success", "handle_error": "handle_error"},
    )

    # Both terminal nodes lead to END
    graph.add_edge("handle_error",   END)
    graph.add_edge("handle_success", END)

    return graph.compile()
