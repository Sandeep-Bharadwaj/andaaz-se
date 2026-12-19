---
name: parallel-subagents
description: Decomposes a request into parallel sub-agent tasks, assigns one agent per concern, tracks each agent's status, queues dependent work, and reports results back to the main conversation. Use in any repository when a request has more than one independent job, or when the user asks to split work across agents.
---

# Parallel sub-agents

Use this skill when a request has more than one concern. The main conversation orchestrates. It does not do every concern itself.

## Orchestration rules

- One agent per concern.
- No cross-touching of other agents' files.
- Report-back on completion.
- Launch independent agents together, in one turn, so they run in parallel.
- Queue a dependent agent until the agent it needs has reported back.
- Do not start a second agent for a concern that already has a running agent. Resume that agent instead.

## 1. Decompose

Split the user request into concerns. A concern is one outcome that can be owned, changed, and verified on its own.

Examples of separate concerns: an access or permissions check, a backend behavior change, a user-interface change, a download or data job, and a status or progress display.

If two parts of the request share one concern, keep them on the same agent. If they are separate concerns, give each its own agent.

## 2. Assign

For each concern, start one sub-agent with a scoped request. The prompt must include:

- The repository or workspace path
- The exact outcome
- The files or systems that agent may change
- The files or systems it must not touch
- Any fact it needs, such as an identifier, account, or test input
- What to return when it finishes

Independent agents start together. A dependent agent waits.

## 3. Dependencies

Queue work that cannot start until another concern finishes.

- Start an agent only when the result it needs already exists, or when it can finish without that result.
- If agent B needs agent A's output, leave B queued and say what it is waiting for.
- Independent checks and interface work can run while a longer job is still going.
- Do not make an agent wait for unrelated work.

Tell the user which agents are running and which are queued, and why.

## 4. Track and report

Keep one status line per agent: queued, running, done, or failed.

When an agent reports back:

- Record its result.
- Start any agent that was waiting on it.
- If other agents for the same request are still running, give a short update.
- When every agent for the request has reported, give one combined answer.

The combined answer names each agent, what it found or changed, and any failure. Do not claim a queued or running agent has finished.

## Agent prompt rules

Every sub-agent prompt must say:

- Re-read a shared file immediately before editing it.
- Change only the files for this concern.
- Do not rewrite another agent's work.
- Report what changed, what was verified, and what failed.

## Install or load

Copy this folder into the target repository:

`.grok/skills/parallel-subagents/SKILL.md`

Keep the folder name and the `SKILL.md` file name. In a new conversation in that repository, invoke the skill by name, `parallel-subagents`, or ask to split the work across agents. The main conversation then follows this file.
