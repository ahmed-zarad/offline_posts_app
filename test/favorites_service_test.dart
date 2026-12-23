import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:hive/hive.dart';
import 'package:offline_posts_app/models/post_model.dart';
import 'package:offline_posts_app/services/favorites_service.dart';

void main() {
  late Directory tempDir;
  late Box<Post> postsBox;
  final service = FavoritesService();

  setUp(() async {
    tempDir = await Directory.systemTemp.createTemp('hive_test');
    Hive.init(tempDir.path);
    if (!Hive.isAdapterRegistered(0)) {
      Hive.registerAdapter(PostAdapter());
    }
    postsBox = await Hive.openBox<Post>('postsBox');
    await Hive.openBox<Post>('favoritesBox');
    await postsBox.add(Post(id: 7, title: 'Title', body: 'Body', userId: 1));
  });

  tearDown(() async {
    await Hive.close();
    await tempDir.delete(recursive: true);
  });

  test('toggleFavorite adds a post, then removes it', () async {
    final post = postsBox.values.first;
    expect(service.isFavorite(7), isFalse);

    await service.toggleFavorite(post);
    expect(service.isFavorite(7), isTrue);
    expect(service.getFavorites().single.title, 'Title');

    await service.toggleFavorite(post);
    expect(service.isFavorite(7), isFalse);
    expect(service.getFavorites(), isEmpty);
  });

  test('favorites survive a refresh and a restart', () async {
    await service.toggleFavorite(postsBox.values.first);

    await postsBox.clear(); // what getPosts() does on every refresh
    expect(service.isFavorite(7), isTrue);

    await Hive.close(); // simulates closing and reopening the app
    await Hive.openBox<Post>('favoritesBox');
    expect(service.getFavorites().single.id, 7);
  });
}
