import { useState } from 'react';
import { Send, Paperclip, Smile, Mic } from 'lucide-react';

export default function InputBar({ onSend }) {
  const [text, setText] = useState('');

  const handleSend = () => {
    const trimmed = text.trim();
    if (!trimmed) return;
    onSend(trimmed);
    setText('');
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="px-4 py-3 bg-white border-t border-slate-100">
      <div className="flex items-end gap-2 bg-slate-100 rounded-2xl px-4 py-2">
        <button className="p-1.5 text-slate-400 hover:text-indigo-500 transition-colors shrink-0">
          <Paperclip size={20} />
        </button>

        <textarea
          value={text}
          onChange={(e) => setText(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Type a message..."
          rows={1}
          className="flex-1 bg-transparent resize-none outline-none text-sm text-slate-800 placeholder-slate-400 py-1.5 max-h-32 leading-relaxed"
          style={{ overflowY: text.split('\n').length > 4 ? 'auto' : 'hidden' }}
        />

        <button className="p-1.5 text-slate-400 hover:text-indigo-500 transition-colors shrink-0">
          <Smile size={20} />
        </button>

        {text.trim() ? (
          <button
            onClick={handleSend}
            className="p-2 bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl transition-colors shrink-0"
          >
            <Send size={18} />
          </button>
        ) : (
          <button className="p-2 bg-slate-200 hover:bg-slate-300 text-slate-500 rounded-xl transition-colors shrink-0">
            <Mic size={18} />
          </button>
        )}
      </div>
    </div>
  );
}
