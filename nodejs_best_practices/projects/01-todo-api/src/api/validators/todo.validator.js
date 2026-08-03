const Joi = require('joi');

// TODO (Exercise 4): These schemas are minimal. Improve them:
// - Add more specific validation (e.g., dueDate must be in the future)
// - Add custom error messages
// - Add a schema for query params (filtering, pagination)

const createTodoSchema = Joi.object({
  title: Joi.string().trim().min(1).max(200).required(),
  description: Joi.string().trim().max(1000).allow('').default(''),
  priority: Joi.string().valid('low', 'medium', 'high').default('medium'),
  dueDate: Joi.date().allow(null).default(null),
});

const todoIdSchema = Joi.object({
  id: Joi.string()
    .pattern(/^[0-9a-fA-F]{24}$/)
    .required()
    .messages({ 'string.pattern.base': 'Invalid todo ID' }),
});

module.exports = { createTodoSchema, todoIdSchema };
