const ApiError = require('../../utils/ApiError');

const validate = (schema, source = 'body') => {
  return (req, res, next) => {
    let dataToValidate;

    if (source === 'all') {
      dataToValidate = {
        body: req.body,
        query: req.query,
        params: req.params,
      };
    } else {
      dataToValidate = req[source];
    }

    const { error, value } = schema.validate(dataToValidate, {
      abortEarly: false,
      stripUnknown: true,
      convert: true,
    });

    if (error) {
      const errors = error.details.map((detail) => ({
        field: detail.path.join('.'),
        message: detail.message.replace(/"/g, ''),
      }));
      return next(new ApiError(400, 'Validation Error', errors));
    }

    if (source === 'all') {
      req.body = value.body || req.body;
      req.query = value.query || req.query;
      req.params = value.params || req.params;
    } else {
      req[source] = value;
    }

    next();
  };
};

module.exports = validate;
