const express = require('express');
const cors = require('cors');

const app = express();
const PORT = process.env.PORT || 3001;
const ANTIGRAVITY = process.env.ANTIGRAVITY_URL || 'http://localhost:8080';

app.use(cors());
app.use(express.json({ limit: '10mb' }));

app.get('/health', (req, res) => {
    res.json({ status: 'ok', service: 'openai-anthropic-bridge' });
});

app.post('/v1/chat/completions', async (req, res) => {
    try {
        const { model, messages, max_tokens } = req.body;

        const systemMsg = messages.find(m => m.role === 'system');
        const convMsgs = messages
            .filter(m => m.role !== 'system')
            .map(m => ({ role: m.role === 'assistant' ? 'assistant' : 'user', content: m.content }));

        const body = {
            model: model || 'gemini-3-flash',
            max_tokens: max_tokens || 8192,
            stream: true,
            messages: convMsgs,
            ...(systemMsg && { system: systemMsg.content })
        };

        const upstream = await fetch(`${ANTIGRAVITY}/v1/messages`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'x-api-key': 'test',
                'anthropic-version': '2023-06-01'
            },
            body: JSON.stringify(body)
        });

        if (!upstream.ok) {
            const err = await upstream.text();
            return res.status(upstream.status).json({ error: err });
        }

        res.setHeader('Content-Type', 'text/event-stream');
        res.setHeader('Cache-Control', 'no-cache');
        res.setHeader('Connection', 'keep-alive');

        const id = `chatcmpl-${Date.now()}`;
        const created = Math.floor(Date.now() / 1000);

        const reader = upstream.body.getReader();
        const dec = new TextDecoder();
        let buf = '';

        while (true) {
            const { done, value } = await reader.read();
            if (done) break;

            buf += dec.decode(value, { stream: true });
            const lines = buf.split('\n');
            buf = lines.pop() ?? '';

            for (const line of lines) {
                if (!line.startsWith('data: ')) continue;
                const raw = line.slice(6).trim();
                if (!raw) continue;

                let ev;
                try { ev = JSON.parse(raw); } catch { continue; }

                if (ev.type === 'content_block_delta' && ev.delta?.type === 'text_delta') {
                    res.write(`data: ${JSON.stringify({
                        id, object: 'chat.completion.chunk', created, model,
                        choices: [{ index: 0, delta: { content: ev.delta.text }, finish_reason: null }]
                    })}\n\n`);
                }

                if (ev.type === 'message_delta' && ev.delta?.stop_reason) {
                    const u = ev.usage;
                    if (u) console.log(`[${new Date().toISOString()}] model=${model} prompt=${u.input_tokens} completion=${u.output_tokens}`);
                    res.write(`data: ${JSON.stringify({
                        id, object: 'chat.completion.chunk', created, model,
                        choices: [{ index: 0, delta: {}, finish_reason: 'stop' }]
                    })}\n\n`);
                    res.write('data: [DONE]\n\n');
                    res.end();
                    return;
                }
            }
        }

        res.write('data: [DONE]\n\n');
        res.end();

    } catch (err) {
        console.error('Bridge error:', err.message);
        if (!res.headersSent) res.status(500).json({ error: err.message });
        else res.end();
    }
});

app.listen(PORT, () => console.log(`Bridge on http://localhost:${PORT} -> ${ANTIGRAVITY}`));
