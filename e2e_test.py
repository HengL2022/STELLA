#!/usr/bin/env python3
"""End-to-end smoke test: drives STELLA's real agent stack against MiniMax.

Stage 1: import stella_core (builds models + dev/critic agents on MiniMax).
Stage 2: run a simple query through dev_agent (single agent + tools).
Prints clear PASS/FAIL markers so we can see exactly how far the stack gets.
"""
import sys, traceback

print("=" * 70)
print("STAGE 1: importing stella_core (model + agent construction on MiniMax)")
print("=" * 70)
try:
    import stella_core
    print("PASS: stella_core imported")
    print("  dev_agent:", type(stella_core.dev_agent).__name__)
    print("  model_id :", getattr(stella_core.gemini_model, "model_id", "?"))
    print("  api_base :", getattr(stella_core.gemini_model, "api_base", "?"))
except Exception as e:
    print("FAIL at import:", type(e).__name__, str(e)[:600])
    traceback.print_exc()
    sys.exit(1)

print()
print("=" * 70)
print("STAGE 2: single-agent run through dev_agent")
print("=" * 70)
query = "What is the gene symbol for the protein p53 in humans? Answer in one sentence."
try:
    result = stella_core.dev_agent.run(query)
    print("PASS: dev_agent.run completed")
    print("-" * 70)
    print("RESULT:", result)
except Exception as e:
    print("FAIL at dev_agent.run:", type(e).__name__, str(e)[:800])
    traceback.print_exc()
    sys.exit(2)

print()
print("E2E SMOKE TEST COMPLETE")
