export const currentUser = {
  id: 'me',
  name: 'You',
  avatar: 'https://api.dicebear.com/9.x/avataaars/svg?seed=me',
  status: 'online',
};

export const contacts = [
  {
    id: '1',
    name: 'Alice Johnson',
    avatar: 'https://api.dicebear.com/9.x/avataaars/svg?seed=alice',
    status: 'online',
    lastMessage: 'Sounds great! See you then 👋',
    lastSeen: '2m ago',
    unread: 2,
  },
  {
    id: '2',
    name: 'Bob Martinez',
    avatar: 'https://api.dicebear.com/9.x/avataaars/svg?seed=bob',
    status: 'away',
    lastMessage: 'Can you share the files?',
    lastSeen: '15m ago',
    unread: 0,
  },
  {
    id: '3',
    name: 'Clara Smith',
    avatar: 'https://api.dicebear.com/9.x/avataaars/svg?seed=clara',
    status: 'online',
    lastMessage: 'The design looks amazing!',
    lastSeen: '1h ago',
    unread: 5,
  },
  {
    id: '4',
    name: 'David Lee',
    avatar: 'https://api.dicebear.com/9.x/avataaars/svg?seed=david',
    status: 'offline',
    lastMessage: 'Let me check that for you.',
    lastSeen: '3h ago',
    unread: 0,
  },
  {
    id: '5',
    name: 'Emma Wilson',
    avatar: 'https://api.dicebear.com/9.x/avataaars/svg?seed=emma',
    status: 'online',
    lastMessage: 'Meeting is at 3pm today.',
    lastSeen: '30m ago',
    unread: 1,
  },
  {
    id: '6',
    name: 'Frank Chen',
    avatar: 'https://api.dicebear.com/9.x/avataaars/svg?seed=frank',
    status: 'offline',
    lastMessage: 'Got it, thanks!',
    lastSeen: 'Yesterday',
    unread: 0,
  },
];

export const messagesByContact = {
  '1': [
    { id: 'm1', senderId: '1', text: 'Hey! Are you free tomorrow?', time: '10:00 AM', type: 'received' },
    { id: 'm2', senderId: 'me', text: "Yes! What's up?", time: '10:02 AM', type: 'sent' },
    { id: 'm3', senderId: '1', text: 'I was thinking we could grab lunch and catch up.', time: '10:03 AM', type: 'received' },
    { id: 'm4', senderId: 'me', text: 'That sounds like a great idea! Where do you have in mind?', time: '10:05 AM', type: 'sent' },
    { id: 'm5', senderId: '1', text: 'Maybe the new Italian place downtown? I heard it\'s really good 🍝', time: '10:06 AM', type: 'received' },
    { id: 'm6', senderId: 'me', text: "Perfect, I've been wanting to try that place. Let's do it!", time: '10:08 AM', type: 'sent' },
    { id: 'm7', senderId: '1', text: 'Sounds great! See you then 👋', time: '10:09 AM', type: 'received' },
  ],
  '2': [
    { id: 'm1', senderId: 'me', text: 'Hi Bob, I finished the report.', time: '9:00 AM', type: 'sent' },
    { id: 'm2', senderId: '2', text: 'Great! Can you share the files?', time: '9:30 AM', type: 'received' },
  ],
  '3': [
    { id: 'm1', senderId: '3', text: 'Hey, I just reviewed the mockups you sent over.', time: 'Yesterday', type: 'received' },
    { id: 'm2', senderId: 'me', text: 'Oh nice! What do you think?', time: 'Yesterday', type: 'sent' },
    { id: 'm3', senderId: '3', text: 'The design looks amazing!', time: 'Yesterday', type: 'received' },
    { id: 'm4', senderId: 'me', text: 'Thank you so much, I worked hard on it!', time: 'Yesterday', type: 'sent' },
    { id: 'm5', senderId: '3', text: 'It really shows. Keep up the great work 🎨', time: 'Yesterday', type: 'received' },
  ],
  '4': [
    { id: 'm1', senderId: 'me', text: "David, can you help me with this bug?", time: 'Mon', type: 'sent' },
    { id: 'm2', senderId: '4', text: 'Sure, what seems to be the issue?', time: 'Mon', type: 'received' },
    { id: 'm3', senderId: 'me', text: "The API isn't returning the expected data.", time: 'Mon', type: 'sent' },
    { id: 'm4', senderId: '4', text: 'Let me check that for you.', time: 'Mon', type: 'received' },
  ],
  '5': [
    { id: 'm1', senderId: '5', text: 'Good morning! Just a reminder.', time: '8:00 AM', type: 'received' },
    { id: 'm2', senderId: '5', text: 'Meeting is at 3pm today.', time: '8:01 AM', type: 'received' },
    { id: 'm3', senderId: 'me', text: 'Thanks for the reminder! I\'ll be there.', time: '8:15 AM', type: 'sent' },
  ],
  '6': [
    { id: 'm1', senderId: 'me', text: 'Frank, I sent you the invoice.', time: 'Sun', type: 'sent' },
    { id: 'm2', senderId: '6', text: 'Got it, thanks!', time: 'Sun', type: 'received' },
  ],
};
