import 'package:flutter/material.dart';

import '../models/comment.dart';
import '../models/post.dart';
import '../services/api_service.dart';
import '../state/favorites_store.dart';

class PostDetailScreen extends StatefulWidget {
  final Post post;
  final FavoritesStore favorites;

  const PostDetailScreen({
    super.key,
    required this.post,
    required this.favorites,
  });

  @override
  State<PostDetailScreen> createState() => _PostDetailScreenState();
}

class _PostDetailScreenState extends State<PostDetailScreen> {
  late final Future<List<Comment>> _commentsFuture;

  @override
  void initState() {
    super.initState();
    _commentsFuture = ApiService().fetchComments(widget.post.id);
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final post = widget.post;

    return Scaffold(
      appBar: AppBar(
        title: Text('Post #${post.id}'),
        actions: [
          AnimatedBuilder(
            animation: widget.favorites,
            builder: (_, __) {
              final fav = widget.favorites.contains(post.id);
              return IconButton(
                tooltip: fav ? 'Remove favorite' : 'Add favorite',
                onPressed: () => widget.favorites.toggle(post.id),
                icon: Icon(
                  fav ? Icons.favorite : Icons.favorite_border,
                  color: fav ? Colors.redAccent : null,
                ),
              );
            },
          ),
        ],
      ),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          Text(post.title, style: theme.textTheme.headlineSmall),
          const SizedBox(height: 8),
          Text('by user ${post.userId}',
              style: theme.textTheme.bodySmall?.copyWith(
                color: theme.colorScheme.onSurfaceVariant,
              )),
          const SizedBox(height: 16),
          Text(post.body, style: theme.textTheme.bodyLarge),
          const Divider(height: 40),
          Text('Comments', style: theme.textTheme.titleMedium),
          const SizedBox(height: 8),
          FutureBuilder<List<Comment>>(
            future: _commentsFuture,
            builder: (context, snapshot) {
              if (snapshot.connectionState != ConnectionState.done) {
                return const Padding(
                  padding: EdgeInsets.all(24),
                  child: Center(child: CircularProgressIndicator()),
                );
              }
              if (snapshot.hasError) {
                return Padding(
                  padding: const EdgeInsets.all(16),
                  child: Text('Failed to load comments: ${snapshot.error}'),
                );
              }
              final comments = snapshot.data ?? const <Comment>[];
              if (comments.isEmpty) {
                return const Padding(
                  padding: EdgeInsets.all(16),
                  child: Text('No comments yet.'),
                );
              }
              return Column(
                children: comments.map(_CommentTile.new).toList(),
              );
            },
          ),
        ],
      ),
    );
  }
}

class _CommentTile extends StatelessWidget {
  final Comment comment;
  const _CommentTile(this.comment);

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    return Card(
      margin: const EdgeInsets.symmetric(vertical: 4),
      child: Padding(
        padding: const EdgeInsets.all(12),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(comment.name,
                style: theme.textTheme.titleSmall
                    ?.copyWith(fontWeight: FontWeight.w600)),
            Text(comment.email,
                style: theme.textTheme.bodySmall?.copyWith(
                  color: theme.colorScheme.primary,
                )),
            const SizedBox(height: 6),
            Text(comment.body, style: theme.textTheme.bodyMedium),
          ],
        ),
      ),
    );
  }
}
