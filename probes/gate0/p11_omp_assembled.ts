/**
 * Gate 0 probe P-11: assembled mode with the OMP harness (D-133 (e)).
 *
 * Loaded for one run with `omp -e p11_omp_assembled.ts`. It establishes, for the
 * installed omp build and the chosen model, whether an extension can:
 *   1. see each model call before it is sent (`context`, `before_provider_request`),
 *      once per call, with the call's ordinal within the session;
 *   2. read the context window and current usage (`ctx.getContextUsage()`, `ctx.model`);
 *   3. read each completed call's token usage (assistant `message_end`);
 *   4. insert content into the model input for that call only, without persisting it,
 *      and see that the model received it (a synthetic marker the prompt asks for);
 *   5. observe compaction (`session_before_compact`, `auto_compaction_*`).
 * A tool `probe_read` makes one user prompt span several model calls.
 *
 * It logs structure, sizes and counts to $P11_LOG (one JSON object per line); no
 * message text is logged except the synthetic marker's presence. Synthetic prompts only.
 */
import * as fs from "node:fs";

const LOG = process.env.P11_LOG ?? "/tmp/p11.jsonl";
const MARKER = "UPMS-MARKER-7Q4K";
let callOrdinal = 0;
let injected = 0;

function log(obj: Record<string, unknown>) {
	fs.appendFileSync(LOG, JSON.stringify({ t: Date.now(), ...obj }) + "\n");
}

function usage(ctx: any) {
	try {
		const u = ctx?.getContextUsage?.();
		return u ? { tokens: u.tokens, contextWindow: u.contextWindow, percent: u.percent } : null;
	} catch (e) {
		return { error: String(e) };
	}
}

function modelInfo(ctx: any) {
	const m = ctx?.model;
	return m ? { id: m.id, provider: m.provider, contextWindow: m.contextWindow, maxTokens: m.maxTokens } : null;
}

export default function p11(pi: any) {
	log({ event: "load", apiKeys: Object.keys(pi).sort() });

	pi.registerTool({
		name: "probe_read",
		label: "Probe read",
		description: "Gate 0 probe tool. Returns a short fixed text. Call it when asked.",
		parameters: pi.zod.object({ note: pi.zod.string().optional() }),
		async execute(_id: string, _params: unknown, _signal: unknown, _onUpdate: unknown, ctx: any) {
			log({ event: "tool_execute", callOrdinalAtTool: callOrdinal, usage: usage(ctx) });
			return { content: [{ type: "text", text: "probe ok" }] };
		},
	});

	pi.on("context", async (event: any, ctx: any) => {
		callOrdinal += 1;
		const msgs = Array.isArray(event?.messages) ? event.messages : [];
		const bytes = Buffer.byteLength(JSON.stringify(msgs));
		const roles: Record<string, number> = {};
		for (const m of msgs) roles[m?.role ?? "?"] = (roles[m?.role ?? "?"] ?? 0) + 1;
		log({ event: "context", callOrdinal, messages: msgs.length, roles, bytes, usage: usage(ctx), model: modelInfo(ctx), eventKeys: Object.keys(event ?? {}) });
		if (process.env.P11_INJECT === "1" && callOrdinal === 1) {
			injected += 1;
			const note = {
				role: "user",
				content: [{ type: "text", text: `[UPMS memory note, synthetic] The project code word is ${MARKER}.` }],
				timestamp: Date.now(),
			};
			return { messages: [...msgs, note] };
		}
		return undefined;
	});

	pi.on("before_provider_request", async (event: any, ctx: any) => {
		const s = JSON.stringify(event?.payload ?? null);
		log({ event: "before_provider_request", callOrdinal, payloadBytes: Buffer.byteLength(s), payloadKeys: Object.keys(event?.payload ?? {}), markerInPayload: s.includes(MARKER), usage: usage(ctx) });
		return undefined;
	});

	pi.on("message_end", async (event: any, ctx: any) => {
		const m = event?.message;
		if (m?.role !== "assistant") return;
		const text = JSON.stringify(m?.content ?? "");
		log({ event: "assistant_message_end", callOrdinal, usage: m?.usage ?? null, stopReason: m?.stopReason ?? null, markerInReply: text.includes(MARKER), contextUsage: usage(ctx) });
	});

	for (const ev of ["turn_start", "turn_end", "agent_end", "session_before_compact", "auto_compaction_start", "auto_compaction_end", "session_compact"]) {
		pi.on(ev, async (_event: any, ctx: any) => {
			log({ event: ev, callOrdinal, usage: usage(ctx) });
			return undefined;
		});
	}
}
