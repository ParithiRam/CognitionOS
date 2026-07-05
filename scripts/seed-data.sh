#!/bin/bash
# Seed demo data for CognitionOS using cognee

echo "Seeding demo data into CognitionOS..."

curl -X POST http://localhost:8000/api/v1/events/ingest/batch \
  -H "Content-Type: application/json" \
  -d '{
    "events": [
      {
        "agent_id": "demo-support-agent",
        "agent_name": "Customer Support Agent",
        "agent_type": "support",
        "framework": "langgraph",
        "event_type": "prompt",
        "event_data": {"prompt": "Help customer with refund request for order ORD-12345", "tokens": 45},
        "metadata": {"customer_id": "CUST-001", "priority": "high"}
      },
      {
        "agent_id": "demo-support-agent",
        "agent_name": "Customer Support Agent",
        "agent_type": "support",
        "framework": "langgraph",
        "event_type": "memory_retrieval",
        "event_data": {"memory_id": "mem-001", "content": "Customer order history: 3 previous purchases, 1 refund. Customer is on Premium plan."},
        "metadata": {"relevance_score": 0.92}
      },
      {
        "agent_id": "demo-support-agent",
        "agent_name": "Customer Support Agent",
        "agent_type": "support",
        "framework": "langgraph",
        "event_type": "tool_call",
        "event_data": {"tool_name": "get_order_details", "input": {"order_id": "ORD-12345"}, "output": {"status": "delivered", "amount": 49.99}},
        "metadata": {"duration_ms": 230}
      },
      {
        "agent_id": "demo-support-agent",
        "agent_name": "Customer Support Agent",
        "agent_type": "support",
        "framework": "langgraph",
        "event_type": "decision",
        "event_data": {"decision": "Approve full refund of $49.99", "reasoning": "Customer meets refund criteria within 30-day policy. Premium customer."},
        "metadata": {"confidence": 0.95}
      },
      {
        "agent_id": "demo-support-agent",
        "agent_name": "Customer Support Agent",
        "agent_type": "support",
        "framework": "langgraph",
        "event_type": "output",
        "event_data": {"output": "Your refund of $49.99 has been approved and will be processed within 3-5 business days."},
        "metadata": {"customer_satisfaction": "positive"}
      },
      {
        "agent_id": "demo-coding-agent",
        "agent_name": "Code Review Agent",
        "agent_type": "engineering",
        "framework": "crewai",
        "event_type": "tool_call",
        "event_data": {"tool_name": "github_pr_review", "input": {"repo": "cognitionos/demo", "pr": "42"}, "output": {"comments": 3, "approved": true}},
        "metadata": {"duration_ms": 1500}
      },
      {
        "agent_id": "demo-coding-agent",
        "agent_name": "Code Review Agent",
        "agent_type": "engineering",
        "framework": "crewai",
        "event_type": "error",
        "event_data": {"error": "GitHub API rate limit exceeded after 2 retries", "retry_count": 2, "suggested_action": "Wait 60 seconds before retrying"},
        "metadata": {"severity": "warning", "impact": "delayed"}
      },
      {
        "agent_id": "demo-research-agent",
        "agent_name": "Market Research Agent",
        "agent_type": "research",
        "framework": "autogen",
        "event_type": "memory_storage",
        "event_data": {"memory_id": "mem-002", "content": "Competitor X launched new AI feature causing 23% market segment growth. Key insight: first-mover advantage in agentic workflows."},
        "metadata": {"source": "web_scrape", "importance": "high"}
      },
      {
        "agent_id": "demo-research-agent",
        "agent_name": "Market Research Agent",
        "agent_type": "research",
        "framework": "autogen",
        "event_type": "decision",
        "event_data": {"decision": "Recommend accelerating agent observability feature roadmap", "reasoning": "Competitor analysis shows market demand growing 23% YoY"},
        "metadata": {"confidence": 0.88}
      }
    ]
  }'

echo ""
echo "Demo data seeded successfully."
echo ""
echo "Cognee will automatically extract entities, build relationships,"
echo "and create a knowledge graph from these events."
echo ""
echo "Try querying: http://localhost:3000"
echo "API docs: http://localhost:8000/docs"
