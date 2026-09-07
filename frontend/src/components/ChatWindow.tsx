import { useEffect, useRef } from 'react';
import MessageBubble from './MessageBubble';
import type { Message } from '../api/chat';

interface Props {
  messages: Message[];
  streamingText: string;
  isStreaming: boolean;
}

export default function ChatWindow({ messages, streamingText, isStreaming }: Props) {
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, streamingText]);

  return (
    <div className="flex-1 overflow-y-auto p-4 space-y-1">
      {messages.length === 0 && !streamingText && (
        <div className="text-center mt-20 animate-fade-in">
          <span className="seal w-20 h-20 text-3xl mx-auto mb-5">诊</span>
          <p className="text-xl font-bold text-tcm-brown">欢迎使用 AI 中医问诊</p>
          <p className="text-sm text-tcm-brown-light mt-2">请输入病人的初步症状<br/>中医师将为您进行望闻问切</p>
        </div>
      )}

      {messages.map((msg) => (
        <MessageBubble key={msg.id} msg={msg} />
      ))}

      {/* 流式渲染中的消息 */}
      {isStreaming && streamingText && (
        <MessageBubble
          msg={{
            id: -1,
            session_id: 0,
            sender: 'assistant',
            content: streamingText,
            created_at: '',
          }}
          isStreaming
        />
      )}

      <div ref={bottomRef} />
    </div>
  );
}
