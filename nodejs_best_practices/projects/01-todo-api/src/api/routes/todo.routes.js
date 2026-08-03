const express = require('express');
const router = express.Router();
const todoController = require('../controllers/todo.controller');
const { auth } = require('../middlewares/auth.middleware');
const validate = require('../middlewares/validate.middleware');
const { createTodoSchema, todoIdSchema } = require('../validators/todo.validator');

// All todo routes require authentication
router.use(auth);

router.post('/', validate(createTodoSchema), todoController.createTodo);
router.get('/', todoController.getTodos);
router.get('/:id', validate(todoIdSchema, 'params'), todoController.getTodoById);
router.delete('/:id', validate(todoIdSchema, 'params'), todoController.deleteTodo);

// TODO (Exercise 6): Add PUT /:id for updating todos

module.exports = router;
