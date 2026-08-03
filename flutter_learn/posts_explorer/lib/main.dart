import 'package:flutter/material.dart';

import 'screens/home_screen.dart';
import 'services/api_service.dart';
import 'state/favorites_store.dart';

void main() {
  runApp(const PostsExplorerApp());
}

class PostsExplorerApp extends StatefulWidget {
  const PostsExplorerApp({super.key});

  @override
  State<PostsExplorerApp> createState() => _PostsExplorerAppState();
}

class _PostsExplorerAppState extends State<PostsExplorerApp> {
  final ApiService _api = ApiService();
  final FavoritesStore _favorites = FavoritesStore();

  @override
  void dispose() {
    _api.dispose();
    _favorites.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Posts Explorer',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(seedColor: Colors.indigo),
        useMaterial3: true,
      ),
      darkTheme: ThemeData(
        colorScheme: ColorScheme.fromSeed(
          seedColor: Colors.indigo,
          brightness: Brightness.dark,
        ),
        useMaterial3: true,
      ),
      home: HomeScreen(api: _api, favorites: _favorites),
    );
  }
}
