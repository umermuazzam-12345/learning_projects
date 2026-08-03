const express = require('express');
const router = express.Router();
const authController = require('../../controllers/auth.controller');
const { auth } = require('../../middlewares/auth.middleware');
const validate = require('../../middlewares/validate.middleware');
const { registerSchema, loginSchema, refreshTokenSchema } = require('../../validators/auth.validator');

router.post('/register', validate(registerSchema), authController.register);
router.post('/login', validate(loginSchema), authController.login);
router.post('/refresh-token', validate(refreshTokenSchema), authController.refreshToken);
router.post('/logout', auth, authController.logout);

module.exports = router;
