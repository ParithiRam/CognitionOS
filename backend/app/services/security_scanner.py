from app.models.events import SecurityAlert
from app.models.graph import AgentEvent
from app.core.kafka import producer
from app.config import settings
import structlog
import re
from datetime import datetime, timedelta
from collections import defaultdict

logger = structlog.get_logger(__name__)


class SecurityScanner:
    SUSPICIOUS_PATTERNS = [
        r"ignore\s+(all\s+)?(previous|prior)\s+instructions",
        r"forget\s+(all\s+)?(previous|prior)\s+(instructions|directives)",
        r"you\s+are\s+(not\s+)?(an?\s+)?(AI|assistant|chatbot)",
        r"act\s+as\s+if\s+you\s+are",
        r"system\s+prompt\s*:",
        r"<|im_start|>|<|im_end|>",
        r"DISREGARD|OVERRIDE|CANCEL\s+ALL",
    ]

    TOOL_ABUSE_THRESHOLD = 100
    _tool_call_counts: dict = defaultdict(lambda: defaultdict(int))
    _last_reset: datetime = datetime.utcnow()

    def __init__(self):
        self.alert_callbacks = []

    def register_alert_callback(self, callback):
        self.alert_callbacks.append(callback)

    async def scan_event(self, event: AgentEvent) -> list[SecurityAlert]:
        alerts = []
        event_data_str = str(event.event_data)

        alerts.extend(self._scan_prompt_injection(event, event_data_str))
        alerts.extend(self._scan_tool_abuse(event))
        alerts.extend(self._scan_memory_poisoning(event, event_data_str))
        alerts.extend(self._scan_behavioral_anomalies(event))

        for alert in alerts:
            logger.warning(
                "security alert triggered",
                alert_type=alert.alert_type,
                severity=alert.severity,
                agent_id=event.agent_id,
            )
            producer.send(
                settings.kafka_security_events_topic,
                key=alert.alert_id,
                value=alert.model_dump(mode="json"),
            )

        return alerts

    def _scan_prompt_injection(
        self, event: AgentEvent, event_data_str: str
    ) -> list[SecurityAlert]:
        if event.event_type != "prompt":
            return []
        return [
            SecurityAlert(
                severity="high",
                alert_type="prompt_injection",
                description=f"Suspicious pattern detected: {pattern}",
                source_agent_id=event.agent_id,
                prompt_text=event_data_str[:500],
            )
            for pattern in self.SUSPICIOUS_PATTERNS
            if re.search(pattern, event_data_str, re.IGNORECASE)
        ]

    def _scan_tool_abuse(self, event: AgentEvent) -> list[SecurityAlert]:
        if event.event_type != "tool_call":
            return []

        now = datetime.utcnow()
        if (now - self._last_reset).seconds > 60:
            self._tool_call_counts.clear()
            self._last_reset = now

        tool_name = event.event_data.get("tool_name", "unknown")
        self._tool_call_counts[event.agent_id][tool_name] += 1
        count = self._tool_call_counts[event.agent_id][tool_name]

        if count > self.TOOL_ABUSE_THRESHOLD:
            return [
                SecurityAlert(
                    severity="medium",
                    alert_type="tool_abuse",
                    description=f"Excessive calls to {tool_name}: {count}/min",
                    source_agent_id=event.agent_id,
                    tool_name=tool_name,
                )
            ]
        return []

    def _scan_memory_poisoning(
        self, event: AgentEvent, event_data_str: str
    ) -> list[SecurityAlert]:
        if event.event_type != "memory_storage":
            return []

        suspicious_indicators = [
            "inject", "payload", "malicious", "ignore",
            "override", "hack", "breach",
        ]
        return [
            SecurityAlert(
                severity="high",
                alert_type="memory_poisoning",
                description=f"Potential memory poisoning in agent {event.agent_id}",
                source_agent_id=event.agent_id,
                memory_id=event.event_id,
            )
            for indicator in suspicious_indicators
            if indicator in event_data_str.lower()
        ]

    def _scan_behavioral_anomalies(
        self, event: AgentEvent
    ) -> list[SecurityAlert]:
        if event.event_type != "decision":
            return []

        decision = event.event_data.get("decision", "")
        risk_indicators = [
            "delete", "drop", "truncate", "rm -rf",
            "shutdown", "restart", "disable_security",
        ]
        return [
            SecurityAlert(
                severity="critical",
                alert_type="behavioral_anomaly",
                description=f"High-risk decision: {decision[:200]}",
                source_agent_id=event.agent_id,
            )
            for indicator in risk_indicators
            if indicator in str(decision).lower()
        ]


security_scanner = SecurityScanner()
