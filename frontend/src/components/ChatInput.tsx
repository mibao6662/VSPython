import { useState } from 'react';

interface Props {
  onSend: (text: string) => void;
  disabled?: boolean;
}

export default function ChatInput({ onSend, disabled }: Props) {
  const [text, setText] = useState('');

  const handleSend = () => {
    const trimmed = text.trim();
    if (!trimmed || disabled) return;
    onSend(trimmed);
    setText('');
  };

  return (
    <div className="flex gap-2 p-3 border-t border-tcm-border bg-tcm-card/80">
      <input
        value={text}
        onChange={(e) => setText(e.target.value)}
        onKeyDown={(e) => e.key === 'Enter' && !e.shiftKey && handleSend()}
        placeholder="描述病人的症状..."
        disabled={disabled}
        className="flex-1"
      />
      <button onClick={handleSend} disabled={disabled || !text.trim()} className="btn-primary shrink-0">
        发送
      </button>
    </div>
  );
}
