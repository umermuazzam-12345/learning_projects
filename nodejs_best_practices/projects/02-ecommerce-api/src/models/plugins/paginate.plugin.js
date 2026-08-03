const paginate = (schema) => {
  schema.statics.paginate = async function (filter = {}, options = {}) {
    const {
      page = 1,
      limit = 10,
      sort = '-createdAt',
      populate = '',
      select = '',
    } = options;

    const skip = (page - 1) * limit;

    const [results, total] = await Promise.all([
      this.find(filter)
        .sort(sort)
        .skip(skip)
        .limit(limit)
        .populate(populate)
        .select(select)
        .lean(),
      this.countDocuments(filter),
    ]);

    return {
      results,
      pagination: {
        page: parseInt(page),
        limit: parseInt(limit),
        totalPages: Math.ceil(total / limit),
        totalResults: total,
      },
    };
  };
};

module.exports = paginate;
