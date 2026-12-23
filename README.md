# Offline Posts App with Favorites

A Flutter app that loads posts from the [JSONPlaceholder API](https://jsonplaceholder.typicode.com/posts), caches them with Hive, and lets the user save favorite posts. Posts and favorites both stay available without internet.

## Features

- Loads posts from the API and caches them in Hive (`postsBox`)
- Shows the cached posts when there is no internet
- Pull to refresh
- Add or remove a favorite by tapping the star; the icon updates immediately
- Favorites screen, opened from the star button in the AppBar
- "No favorites yet" message when there are no favorites
- Favorites are kept after a refresh, an app restart, and in airplane mode

## Screenshots

Taken on an Android 13 emulator. The last two were taken after closing the app, turning on airplane mode, and opening it again.

| Posts list | Post marked as favorite |
|---|---|
| ![Posts list](screenshots/1_posts.png) | ![Favorite star](screenshots/2_favorite_star.png) |

| Favorites screen | Empty favorites |
|---|---|
| ![Favorites screen](screenshots/3_favorites.png) | ![No favorites yet](screenshots/4_empty.png) |

| Posts in airplane mode | Favorites in airplane mode |
|---|---|
| ![Posts offline](screenshots/5_offline_posts.png) | ![Favorites offline](screenshots/6_offline_favorites.png) |

## Project structure

```
lib/
├── main.dart                    // starts Hive, opens boxes, runs the app
├── models/
│   ├── post_model.dart          // Post class + Hive annotations
│   └── post_model.g.dart        // Hive adapter
├── services/
│   ├── post_service.dart        // API first, Hive as a fallback
│   └── favorites_service.dart   // toggleFavorite, isFavorite, getFavorites
└── screens/
    ├── posts_screen.dart        // posts list + star button
    └── favorites_screen.dart    // saved favorites
```

## How favorites work

- Favorites have their own box, `favoritesBox`. `getPosts()` clears `postsBox` on every refresh, so favorites stored there would be lost.
- The post `id` is the key, so `containsKey(id)` checks whether a post is a favorite and `delete(id)` removes it.
- A `HiveObject` can only live in one box, so a copy of the post is saved in `favoritesBox`.
- `ValueListenableBuilder` listens to the box and rebuilds the UI when it changes.

## How to run

The platform folders are not in the repository, so create them first:

```
flutter create --platforms=android --project-name offline_posts_app .
flutter pub get
flutter run
```

To run the favorites tests:

```
flutter test test/favorites_service_test.dart
```

To regenerate the Hive adapter after changing the model:

```
dart run build_runner build --delete-conflicting-outputs
```

## Testing offline mode

1. Run the app with internet on and mark a few posts as favorites.
2. Close the app and turn on airplane mode.
3. Open the app again. The posts and the favorites should still be there.
