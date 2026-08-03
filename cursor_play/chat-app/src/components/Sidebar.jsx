import { useState } from 'react';
import { Search, Edit, MoreVertical, MessageSquare } from 'lucide-react';
import { contacts } from '../data/mockData';

const statusColors = {
  online: 'bg-emerald-400',
  away: 'bg-amber-400',
  offline: 'bg-slate-400',
};

function ContactItem({ contact, isActive, onClick }) {
  return (
    <button
      onClick={() => onClick(contact)}
      className={`w-full flex items-center gap-3 px-4 py-3 hover:bg-slate-100 transition-colors cursor-pointer ${
        isActive ? 'bg-indigo-50 border-r-2 border-indigo-500' : ''
      }`}
    >
      <div className="relative shrink-0">
        <img
          src={contact.avatar}
          alt={contact.name}
          className="w-12 h-12 rounded-full bg-slate-200 object-cover"
        />
        <span
          className={`absolute bottom-0 right-0 w-3 h-3 rounded-full border-2 border-white ${statusColors[contact.status]}`}
        />
      </div>
      <div className="flex-1 min-w-0 text-left">
        <div className="flex items-center justify-between">
          <span className={`font-semibold text-sm truncate ${isActive ? 'text-indigo-700' : 'text-slate-800'}`}>
            {contact.name}
          </span>
          <span className="text-xs text-slate-400 shrink-0 ml-2">{contact.lastSeen}</span>
        </div>
        <div className="flex items-center justify-between mt-0.5">
          <span className="text-xs text-slate-500 truncate">{contact.lastMessage}</span>
          {contact.unread > 0 && (
            <span className="ml-2 shrink-0 bg-indigo-500 text-white text-xs font-bold rounded-full w-5 h-5 flex items-center justify-center">
              {contact.unread}
            </span>
          )}
        </div>
      </div>
    </button>
  );
}

export default function Sidebar({ activeContact, onSelectContact, mobileOpen, onClose }) {
  const [search, setSearch] = useState('');

  const filtered = contacts.filter((c) =>
    c.name.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <>
      {mobileOpen && (
        <div
          className="fixed inset-0 bg-black/40 z-20 md:hidden"
          onClick={onClose}
        />
      )}
      <aside
        className={`
          fixed md:relative z-30 md:z-auto
          top-0 left-0 h-full
          w-80 bg-white border-r border-slate-200
          flex flex-col
          transition-transform duration-300
          ${mobileOpen ? 'translate-x-0' : '-translate-x-full'}
          md:translate-x-0
        `}
      >
        {/* Header */}
        <div className="flex items-center justify-between px-4 py-4 border-b border-slate-100">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 bg-indigo-600 rounded-lg flex items-center justify-center">
              <MessageSquare size={16} className="text-white" />
            </div>
            <h1 className="font-bold text-lg text-slate-800">Chatter</h1>
          </div>
          <div className="flex items-center gap-1">
            <button className="p-2 rounded-lg hover:bg-slate-100 text-slate-500 transition-colors">
              <Edit size={18} />
            </button>
            <button className="p-2 rounded-lg hover:bg-slate-100 text-slate-500 transition-colors">
              <MoreVertical size={18} />
            </button>
          </div>
        </div>

        {/* Search */}
        <div className="px-4 py-3 border-b border-slate-100">
          <div className="relative">
            <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" />
            <input
              type="text"
              placeholder="Search conversations..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="w-full pl-9 pr-4 py-2 bg-slate-100 rounded-xl text-sm text-slate-700 placeholder-slate-400 outline-none focus:bg-slate-200 transition-colors"
            />
          </div>
        </div>

        {/* Section label */}
        <div className="px-4 pt-3 pb-1">
          <span className="text-xs font-semibold uppercase tracking-wider text-slate-400">Messages</span>
        </div>

        {/* Contact list */}
        <div className="flex-1 overflow-y-auto">
          {filtered.length > 0 ? (
            filtered.map((contact) => (
              <ContactItem
                key={contact.id}
                contact={contact}
                isActive={activeContact?.id === contact.id}
                onClick={(c) => { onSelectContact(c); onClose(); }}
              />
            ))
          ) : (
            <div className="flex flex-col items-center justify-center h-32 text-slate-400">
              <Search size={24} className="mb-2 opacity-50" />
              <p className="text-sm">No contacts found</p>
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="px-4 py-3 border-t border-slate-100 flex items-center gap-3">
          <div className="relative">
            <img
              src="https://api.dicebear.com/9.x/avataaars/svg?seed=me"
              alt="You"
              className="w-9 h-9 rounded-full bg-slate-200"
            />
            <span className="absolute bottom-0 right-0 w-2.5 h-2.5 rounded-full border-2 border-white bg-emerald-400" />
          </div>
          <div className="flex-1 min-w-0">
            <p className="text-sm font-semibold text-slate-800">You</p>
            <p className="text-xs text-emerald-500">Online</p>
          </div>
        </div>
      </aside>
    </>
  );
}
