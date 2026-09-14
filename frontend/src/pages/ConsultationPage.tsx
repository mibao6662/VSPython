import { useState, useCallback, useRef, useEffect } from 'react';
import { useAuth } from '../hooks/useAuth';
import SessionList from '../components/SessionList';
import ChatWindow from '../components/ChatWindow';
import ChatInput from '../components/ChatInput';
import SyndromeHintPanel from '../components/SyndromeHintPanel';
import * as chatApi from '../api/chat';
import type { Message, Session, SyndromeEvent } from '../api/chat';

export default function ConsultationPage() {
  const { isLoggedIn } = useAuth();

  const [sessionsRefresh, setSessionsRefresh] = useState(0);
  const [activeSession, setActiveSession] = useState<Session | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [streamingText, setStreamingText] = useState('');
  const [isStreaming, setIsStreaming] = useState(false);
  const [syndromeHint, setSyndromeHint] = useState<SyndromeEvent | null>(null);
  const abortRef = useRef<AbortController | null>(null);
  // 用 ref 持有 activeSession 避免 SSE 回调中的闭包过期问题
  const sessionRef = useRef<Session | null>(null);
  // 用 ref 累积流式文本，onDone 时安全读取完整回答（避免 state 异步时序导致丢失）
  const streamingRef = useRef('');

  // 同步 ref
  useEffect(() => {
    sessionRef.current = activeSession;
  }, [activeSession]);

  // 组件卸载时取消进行中的 SSE 流
  useEffect(() => {
    return () => {
      abortRef.current?.abort();
    };
  }, []);

  const handleSelectSession = useCallback(async (s: Session) => {
    // 取消当前正在进行的流
    abortRef.current?.abort();
    abortRef.current = null;
    setActiveSession(s);
    setStreamingText('');
    streamingRef.current = '';
    setIsStreaming(false);
    setSyndromeHint(null);
    try {
      const msgs = await chatApi.getMessages(s.id);
      setMessages(msgs);
    } catch {
      setMessages([]);
    }
  }, []);

  const handleNewSession = useCallback(async () => {
    abortRef.current?.abort();
    abortRef.current = null;
    const title = window.prompt('请输入会话标题：', '新的问诊');
    if (!title?.trim()) return;
    try {
      const s = await chatApi.createSession(title.trim());
      setSessionsRefresh((k) => k + 1);
      setActiveSession(s);
      setMessages([]);
      setStreamingText('');
      streamingRef.current = '';
      setIsStreaming(false);
      setSyndromeHint(null);
    } catch {
      alert('创建会话失败');
    }
  }, []);

  const handleSend = useCallback(async (text: string) => {
    const session = sessionRef.current;
    if (!session) return;

    const userMsg: Message = {
      id: Date.now(),
      session_id: session.id,
      sender: 'user',
      content: text,
      created_at: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, userMsg]);
    setStreamingText('');
    streamingRef.current = '';
    setIsStreaming(true);
    setSyndromeHint(null);

    abortRef.current = chatApi.sendMessageStream(
      session.id,
      text,
      (chunk) => {
        streamingRef.current += chunk;   // 同步累积到 ref
        setStreamingText((prev) => prev + chunk);
      },
      (msgId) => {
        // 使用 ref 获取最新的 session，避免闭包过期
        const currentSession = sessionRef.current;
        if (!currentSession) return;

        // 先拿到流式累积的完整文本
        const finalText = streamingRef.current;
        streamingRef.current = '';

        // 去重：若该 message_id 已存在则不再重复添加
        setMessages((prev) => {
          if (prev.some((m) => m.id === msgId)) return prev;
          const aiMsg: Message = {
            id: msgId,
            session_id: currentSession.id,
            sender: 'assistant',
            content: finalText,
            created_at: new Date().toISOString(),
          };
          return [...prev, aiMsg];
        });
        setStreamingText('');
        setIsStreaming(false);
      },
      (err) => {
        streamingRef.current = '';
        setStreamingText('');
        setIsStreaming(false);
        alert('AI 回复失败: ' + err);
      },
      (e) => setSyndromeHint(e)
    );
  }, []);

  if (!isLoggedIn) {
    return (
      <div className="text-center py-20">
        <p className="text-4xl mb-3">🔒</p>
        <p className="text-tcm-brown font-medium">请先登录</p>
        <p className="text-sm text-tcm-brown-light mt-1">登录后即可使用 AI 模拟问诊功能</p>
      </div>
    );
  }

  return (
    <div className="flex flex-col lg:flex-row lg:h-[calc(100vh-56px-32px)]">
      <SessionList
        activeId={activeSession?.id ?? null}
        onSelect={handleSelectSession}
        onNew={handleNewSession}
        refreshKey={sessionsRefresh}
      />
      <div className="flex-1 flex flex-col min-w-0">
        {activeSession ? (
          <>
            <div className="px-4 py-2 border-b border-tcm-border bg-tcm-card/60 text-sm font-medium text-tcm-brown flex items-center gap-2">
              📋 {activeSession.title}
            </div>
            <ChatWindow messages={messages} streamingText={streamingText} isStreaming={isStreaming} />
            <ChatInput onSend={handleSend} disabled={isStreaming} />
          </>
        ) : (
          <div className="flex-1 flex items-center justify-center">
            <div className="text-center animate-fade-in">
              <span className="seal w-16 h-16 text-2xl mx-auto mb-4">诊</span>
              <p className="text-tcm-brown font-bold text-lg">选择或创建一个问诊会话</p>
              <p className="text-xs text-tcm-brown-light mt-1">点击左侧「＋ 新问诊」开始 AI 中医咨询</p>
            </div>
          </div>
        )}
      </div>
      {activeSession && <SyndromeHintPanel data={syndromeHint} />}
    </div>
  );
}
