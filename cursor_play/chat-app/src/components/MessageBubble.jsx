import { Check, CheckCheck } from 'lucide-react';

export default function MessageBubble({ message, senderAvatar }) {
  const isSent = message.type === 'sent';

  return (
    <div className={`flex items-end gap-2 ${isSent ? 'flex-row-reverse' : 'flex-row'}`}>
      {!isSent && (
        <img
          src={senderAvatar}
          alt="avatar"
          className="w-8 h-8 rounded-full bg-slate-200 object-cover shrink-0 mb-1"
        />
      )}

      <div className={`max-w-[72%] flex flex-col ${isSent ? 'items-end' : 'items-start'}`}>
        <div
          className={`px-4 py-2.5 rounded-2xl text-sm leading-relaxed shadow-sm ${
            isSent
              ? 'bg-indigo-600 text-white rounded-br-sm'
              : 'bg-white text-slate-800 rounded-bl-sm border border-slate-100'
          }`}
        >
          {message.text}
        </div>
        <div className={`flex items-center gap-1 mt-1 ${isSent ? 'flex-row-reverse' : 'flex-row'}`}>
          <span className="text-xs text-slate-400">{message.time}</span>
          {isSent && <CheckCheck size={13} className="text-indigo-400" />}
        </div>
      </div>
    </div>
  );
}
