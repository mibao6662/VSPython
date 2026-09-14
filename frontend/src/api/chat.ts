import client from './client';

export interface Session {
  id: number;
  title: string;
  created_at: string;
}

export interface Message {
  id: number;
  session_id: number;
  sender: 'user' | 'assistant';
  content: string;
  reasoning_content?: string | null;
  created_at: string;
}

export interface SyndromeCandidate {
  syndrome: string;
  confidence: number;
  matched: string[];
  formulas: string[];
  herbs: string[];
}

export interface SyndromeEvent {
  symptoms: string[];
  candidates: SyndromeCandidate[];
}

export async function createSession(title: string): Promise<Session> {
  const res = await client.post('/chat/session', { title });
  return res.data;
}

export async function listSessions(): Promise<Session[]> {
  const res = await client.get('/chat/sessions');
  return res.data;
}

export async function getMessages(sessionId: number): Promise<Message[]> {
  const res = await client.get(`/chat/session/${sessionId}/messages`);
  return res.data;
}

/**
 * SSE 流式发送消息。
 * onContent: 每收到一段增量文本时回调
 * onDone: 流结束时回调，传入最终 message_id
 * onError: 出错时回调
 * onSyndrome: 收到本地辨证结果时回调（在正文之前推送）
 */
export function sendMessageStream(
  sessionId: number,
  content: string,
  onContent: (text: string) => void,
  onDone: (messageId: number) => void,
  onError: (err: string) => void,
  onSyndrome: (e: SyndromeEvent) => void
): AbortController {
  const controller = new AbortController();
  const token = localStorage.getItem('tcm_token');

  fetch('/api/chat/message', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      Authorization: `Bearer ${token}`,
    },
    body: JSON.stringify({ session_id: sessionId, content }),
    signal: controller.signal,
  })
    .then(async (res) => {
      if (!res.ok) throw new Error((await res.json()).detail || '请求失败');
      const reader = res.body?.getReader();
      if (!reader) throw new Error('无法读取流');

      const decoder = new TextDecoder();
      let buffer = '';

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, { stream: true });

        // 解析 SSE 事件
        const lines = buffer.split('\n');
        buffer = lines.pop() || '';
        for (const line of lines) {
          if (line.startsWith('data: ')) {
            try {
              const data = JSON.parse(line.slice(6));
              if (data.type === 'content') {
                onContent(data.text);
              } else if (data.type === 'syndrome') {
                onSyndrome({ symptoms: data.symptoms ?? [], candidates: data.candidates ?? [] });
              } else if (data.type === 'done') {
                onDone(data.message_id);
              } else if (data.type === 'error') {
                onError(data.text);
              }
            } catch { /* 忽略解析错误 */ }
          }
        }
      }
    })
    .catch((err) => {
      if (err.name !== 'AbortError') {
        onError(err.message);
      }
    });

  return controller;
}
