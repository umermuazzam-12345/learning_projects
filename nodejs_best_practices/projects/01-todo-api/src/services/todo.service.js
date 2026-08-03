const Todo = require('../models/todo.model');
const ApiError = require('../utils/ApiError');

const createTodo = async (userId, todoData) => {
  const todo = await Todo.create({
    ...todoData,
    user: userId,
  });
  return todo;
};

const getTodos = async (userId, query = {}) => {
  // TODO (Exercise 6): Add filtering by completed status
  // TODO (Exercise 6): Add pagination (page, limit)
  // TODO (Exercise 6): Add sorting options

  const todos = await Todo.find({ user: userId }).sort({ createdAt: -1 });
  return todos;
};

const getTodoById = async (todoId, userId) => {
  const todo = await Todo.findOne({ _id: todoId, user: userId });

  if (!todo) {
    throw new ApiError(404, 'Todo not found');
  }

  return todo;
};

const deleteTodo = async (todoId, userId) => {
  const todo = await Todo.findOneAndDelete({ _id: todoId, user: userId });

  if (!todo) {
    throw new ApiError(404, 'Todo not found');
  }

  return todo;
};

// TODO (Exercise 6): Implement updateTodo
// const updateTodo = async (todoId, userId, updateData) => { ... };

module.exports = { createTodo, getTodos, getTodoById, deleteTodo };
