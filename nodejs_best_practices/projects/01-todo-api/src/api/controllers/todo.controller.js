const todoService = require('../../services/todo.service');
const asyncHandler = require('../../utils/asyncHandler');
const ApiResponse = require('../../utils/ApiResponse');

const createTodo = asyncHandler(async (req, res) => {
  const todo = await todoService.createTodo(req.user._id, req.body);
  res.status(201).json(new ApiResponse(201, todo, 'Todo created'));
});

const getTodos = asyncHandler(async (req, res) => {
  const todos = await todoService.getTodos(req.user._id, req.query);
  res.status(200).json(new ApiResponse(200, todos, 'Todos fetched'));
});

const getTodoById = asyncHandler(async (req, res) => {
  const todo = await todoService.getTodoById(req.params.id, req.user._id);
  res.status(200).json(new ApiResponse(200, todo, 'Todo fetched'));
});

const deleteTodo = asyncHandler(async (req, res) => {
  await todoService.deleteTodo(req.params.id, req.user._id);
  res.status(200).json(new ApiResponse(200, null, 'Todo deleted'));
});

module.exports = { createTodo, getTodos, getTodoById, deleteTodo };
