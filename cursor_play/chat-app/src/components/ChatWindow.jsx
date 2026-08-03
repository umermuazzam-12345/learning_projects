import { useEffect, useRef } from 'react';
import { Phone, Video, Search, MoreVertical, ChevronLeft } from 'lucide-react';
import MessageBubble from './MessageBubble';
import InputBar from './InputBar';

const statusColors = {
  online: 'bg-emerald-400',
  away: 'bg-amber-400',
  offline: 'bg-slate-400',
};

const statusText = {
  online: 'Online',
  away: 'Away',
  offline: 'Offline',
};

export default function ChatWindow({ contact, messages, onSend, onBack }) {
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  if (!contact) {
    return (
      <div className="flex-1 flex flex-col items-center justify-center bg-slate-50 gap-4">
        <div className="w-20 h-20 rounded-full bg-indigo-100 flex items-center justify-center">
          <svg width="40" height="40" viewBox="0 0 24 24" fill="none" className="text-indigo-400">
            <path
              d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"
              stroke="currentColor"
              strokeWidth="2"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
          </svg>
        </div>
        <div className="text-center">
          <h2 className="text-xl font-semibold text-slate-700">Welcome to Chatter</h2>
          <p className="text-sm text-slate-400 mt-1">Select a conversation to start messaging</p>
        </div>
      </div>
    );
  }

  return (
    <div className="flex-1 flex flex-col bg-slate-50 min-w-0">
      {/* Header */}
      <div className="flex items-center gap-3 px-4 py-3 bg-white border-b border-slate-100 shadow-sm">
        <button
          onClick={onBack}
          className="md:hidden p-1.5 rounded-lg hover:bg-slate-100 text-slate-500 transition-colors"
        >
          <ChevronLeft size={22} />
        </button>

        <div className="relative shrink-0">
          <img
            src={contact.avatar}
            alt={contact.name}
            className="w-10 h-10 rounded-full bg-slate-200 object-cover"
          />
          <span
            className={`absolute bottom-0 right-0 w-2.5 h-2.5 rounded-full border-2 border-white ${statusColors[contact.status]}`}
          />
        </div>

        <div className="flex-1 min-w-0">
          <p className="font-semibold text-slate-800 truncate">{contact.name}</p>
          <p className={`text-xs font-medium ${contact.status === 'online' ? 'text-emerald-500' : 'text-slate-400'}`}>
            {statusText[contact.status]}
          </p>
        </div>

        <div className="flex items-center gap-1">
          <button className="p-2 rounded-lg hover:bg-slate-100 text-slate-500 transition-colors">
            <Phone size={18} />
          </button>
          <button className="p-2 rounded-lg hover:bg-slate-100 text-slate-500 transition-colors">
            <Video size={18} />
          </button>
          <button className="p-2 rounded-lg hover:bg-slate-100 text-slate-500 transition-colors">
            <Search size={18} />
          </button>
          <button className="p-2 rounded-lg hover:bg-slate-100 text-slate-500 transition-colors">
            <MoreVertical size={18} />
          </button>
        </div>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto px-4 py-4 flex flex-col gap-3">
        {messages.map((msg) => (
          <MessageBubble
            key={msg.id}
            message={msg}
            senderAvatar={contact.avatar}
          />
        ))}
        <div ref={bottomRef} />
      </div>

      {/* Input */}
      <InputBar onSend={onSend} />
    </div>
  );
}
