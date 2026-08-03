import { useState } from 'react';
import Sidebar from './components/Sidebar';
import ChatWindow from './components/ChatWindow';
import { messagesByContact, contacts } from './data/mockData';

export default function App() {
  const [activeContact, setActiveContact] = useState(contacts[0]);
  const [allMessages, setAllMessages] = useState(messagesByContact);
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const messages = activeContact ? (allMessages[activeContact.id] || []) : [];

  const handleSend = (text) => {
    if (!activeContact) return;

    const newMsg = {
      id: `msg-${Date.now()}`,
      senderId: 'me',
      text,
      time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      type: 'sent',
    };

    setAllMessages((prev) => ({
      ...prev,
      [activeContact.id]: [...(prev[activeContact.id] || []), newMsg],
    }));
  };

  return (
    <div className="h-screen flex overflow-hidden bg-slate-50 font-sans">
      <Sidebar
        activeContact={activeContact}
        onSelectContact={(c) => { setActiveContact(c); setSidebarOpen(false); }}
        mobileOpen={sidebarOpen}
        onClose={() => setSidebarOpen(false)}
      />
      <ChatWindow
        contact={activeContact}
        messages={messages}
        onSend={handleSend}
        onBack={() => setSidebarOpen(true)}
      />
    </div>
  );
}
