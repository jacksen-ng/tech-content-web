"""Dependency providers for FastAPI routes.

Each provider returns a lazily-constructed resource (object store wrapper,
library index, analysis agent, main agent, session store). Keeping
construction behind Depends() means cold-start cost is paid only when a
route actually needs the resource, which matches the serverless posture
in CLAUDE.md §9.

MainAgent and KnowledgeAgent are singletons; the active LLM provider
for chat turns is per-request and resolved inside the chat route via
`agents.providers.get_provider(name)` (see api/routes/chat.py).
KnowledgeAgent always uses the OpenAI provider — its JSON
availability judgments are cheap and bounded, and there is no UX
benefit to letting the user route those through a different provider.
"""

from agents.analysis_agent import AnalysisAgent, get_analysis_agent
from agents.knowledge_agent import KnowledgeAgent
from agents.main_agent import MainAgent
from agents.providers import get_provider
from chat.session_store import SessionStore, get_session_store
from library.index import LibraryIndex, get_library_index


def library_index_dep() -> LibraryIndex:
    return get_library_index()


def analysis_agent_dep() -> AnalysisAgent:
    return get_analysis_agent()


def session_store_dep() -> SessionStore:
    return get_session_store()


_main_agent: MainAgent | None = None
_knowledge_agent: KnowledgeAgent | None = None


def knowledge_agent_dep() -> KnowledgeAgent:
    global _knowledge_agent
    if _knowledge_agent is None:
        _knowledge_agent = KnowledgeAgent(
            provider=get_provider("openai"),
            library_index=get_library_index(),
        )
    return _knowledge_agent


def main_agent_dep() -> MainAgent:
    global _main_agent
    if _main_agent is None:
        _main_agent = MainAgent(
            library_index=get_library_index(),
            analysis=get_analysis_agent(),
            knowledge=knowledge_agent_dep(),
        )
    return _main_agent
