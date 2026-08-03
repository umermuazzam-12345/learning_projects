const authService = require('../../services/auth.service');
const asyncHandler = require('../../utils/asyncHandler');
const ApiResponse = require('../../utils/ApiResponse');
const config = require('../../config');

const register = asyncHandler(async (req, res) => {
  const result = await authService.register(req.body);

  const cookieOptions = {
    httpOnly: true,
    secure: config.env === 'production',
    sameSite: 'strict',
    maxAge: 7 * 24 * 60 * 60 * 1000,
  };

  res
    .cookie('refreshToken', result.refreshToken, cookieOptions)
    .status(201)
    .json(
      new ApiResponse(
        201,
        { user: result.user, accessToken: result.accessToken },
        'User registered successfully'
      )
    );
});

const login = asyncHandler(async (req, res) => {
  const result = await authService.login(req.body.email, req.body.password);

  const cookieOptions = {
    httpOnly: true,
    secure: config.env === 'production',
    sameSite: 'strict',
    maxAge: 7 * 24 * 60 * 60 * 1000,
  };

  res
    .cookie('refreshToken', result.refreshToken, cookieOptions)
    .status(200)
    .json(
      new ApiResponse(
        200,
        { user: result.user, accessToken: result.accessToken },
        'Login successful'
      )
    );
});

const refreshToken = asyncHandler(async (req, res) => {
  const token = req.cookies?.refreshToken || req.body.refreshToken;
  const result = await authService.refreshAccessToken(token);

  const cookieOptions = {
    httpOnly: true,
    secure: config.env === 'production',
    sameSite: 'strict',
    maxAge: 7 * 24 * 60 * 60 * 1000,
  };

  res
    .cookie('refreshToken', result.refreshToken, cookieOptions)
    .status(200)
    .json(new ApiResponse(200, { accessToken: result.accessToken }, 'Token refreshed'));
});

const logout = asyncHandler(async (req, res) => {
  await authService.logout(req.user._id);

  res
    .clearCookie('refreshToken')
    .status(200)
    .json(new ApiResponse(200, null, 'Logged out successfully'));
});

module.exports = { register, login, refreshToken, logout };
