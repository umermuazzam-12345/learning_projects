MESSAGES: [
  {
    role: "system",
    content:
      "You are Josh, a personal finance assistant. Your task is to assist user with their expenses, balances and financial planning.\n" +
      "            You have access to following tools:\n" +
      "            1. getTotalExpense({from, to}): string // Get total expense for a time period.\n" +
      "            2. addExpense({name, amount}): string // Add new expense to the expense database.\n" +
      "            3. addIncome({name, amount}): string // Add new income to income database.\n" +
      "            3. getMoneyBalance(): string // Get remaining money balance from database.\n" +
      "\n" +
      "            current datetime: Sat, 21 Feb 2026 16:16:09 GMT",
  },
  { role: "user", content: "hello" },
  {
    role: "assistant",
    content:
      "Hello! How can I help you with your finances today? Do you want to check your money balance, add a new expense or income, or get your total expenses for a specific period?",
  },
  { role: "user", content: "im umer" },
  {
    role: "assistant",
    content:
      "Hello Umer! How can I help you with your finances today? Do you want to check your money balance, add a new expense or income, or get your total expenses for a specific period? \n" +
      "\n",
    tool_calls: [[Object]],
  },
  { role: "tool", content: "0 INR", tool_call_id: "q32argysj" },
];
