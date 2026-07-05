#!/bin/bash
# Initialize Neo4j graph constraints and indexes

echo "Initializing Neo4j graph schema..."

NEO4J_URI="${NEO4J_URI:-bolt://localhost:7687}"
NEO4J_USER="${NEO4J_USER:-neo4j}"
NEO4J_PASSWORD="${NEO4J_PASSWORD:-cognitionos-dev}"

cypher-shell -a "$NEO4J_URI" -u "$NEO4J_USER" -p "$NEO4J_PASSWORD" <<EOF
CREATE CONSTRAINT agent_id IF NOT EXISTS FOR (a:Agent) REQUIRE a.id IS UNIQUE;
CREATE CONSTRAINT event_id IF NOT EXISTS FOR (e:Event) REQUIRE e.id IS UNIQUE;
CREATE INDEX agent_type_idx IF NOT EXISTS FOR (a:Agent) ON (a.type);
CREATE INDEX event_type_idx IF NOT EXISTS FOR (e:Event) ON (e.type);
CREATE INDEX event_timestamp_idx IF NOT EXISTS FOR (e:Event) ON (e.timestamp);

CALL gds.graph.create('agentEventGraph', ['Agent', 'Event'], '*');
EOF

echo "Schema initialized."
