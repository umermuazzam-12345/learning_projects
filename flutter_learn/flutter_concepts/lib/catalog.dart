import 'package:flutter/material.dart';

import 'models/demo.dart';

// One import per demo screen. Grouped by category to match the catalog below.
import 'demos/dart/dart_basics_demo.dart';
import 'demos/dart/async_demo.dart';
import 'demos/widgets/stateless_stateful_demo.dart';
import 'demos/widgets/common_widgets_demo.dart';
import 'demos/layout/row_column_demo.dart';
import 'demos/layout/container_demo.dart';
import 'demos/layout/stack_demo.dart';
import 'demos/layout/wrap_demo.dart';
import 'demos/layout/listview_demo.dart';
import 'demos/layout/gridview_demo.dart';
import 'demos/layout/slivers_demo.dart';
import 'demos/layout/responsive_demo.dart';
import 'demos/theming/theming_demo.dart';
import 'demos/theming/text_styles_demo.dart';
import 'demos/state/setstate_demo.dart';
import 'demos/state/value_notifier_demo.dart';
import 'demos/state/inherited_widget_demo.dart';
import 'demos/state/change_notifier_demo.dart';
import 'demos/state/provider_demo.dart';
import 'demos/navigation/navigation_basics_demo.dart';
import 'demos/navigation/named_routes_demo.dart';
import 'demos/navigation/tabs_drawer_demo.dart';
import 'demos/async/future_builder_demo.dart';
import 'demos/async/stream_builder_demo.dart';
import 'demos/async/http_demo.dart';
import 'demos/forms/textfield_demo.dart';
import 'demos/forms/form_validation_demo.dart';
import 'demos/animation/implicit_animation_demo.dart';
import 'demos/animation/explicit_animation_demo.dart';
import 'demos/animation/hero_demo.dart';
import 'demos/gestures/gestures_demo.dart';
import 'demos/persistence/shared_prefs_demo.dart';
import 'demos/lifecycle/lifecycle_demo.dart';
import 'demos/adaptive/cupertino_demo.dart';

/// The single source of truth for everything in the app. The home screen reads
/// this list and renders it; adding a new concept is just adding one entry.
final List<DemoCategory> catalog = [
  DemoCategory(
    name: 'Dart language',
    icon: Icons.code,
    demos: [
      Demo(
        title: 'Dart basics',
        subtitle: 'Types, null safety, records, pattern matching',
        builder: (_) => const DartBasicsDemo(),
      ),
      Demo(
        title: 'Async & Futures',
        subtitle: 'Future, async/await, Future.wait, Streams',
        builder: (_) => const AsyncDemo(),
      ),
    ],
  ),
  DemoCategory(
    name: 'Widgets',
    icon: Icons.widgets,
    demos: [
      Demo(
        title: 'Stateless vs Stateful',
        subtitle: 'The core widget distinction, side by side',
        builder: (_) => const StatelessStatefulDemo(),
      ),
      Demo(
        title: 'Common widgets',
        subtitle: 'Buttons, icons, chips, badges, indicators',
        builder: (_) => const CommonWidgetsDemo(),
      ),
    ],
  ),
  DemoCategory(
    name: 'Layout',
    icon: Icons.dashboard,
    demos: [
      Demo(
        title: 'Row & Column',
        subtitle: 'Flexbox: alignment, Expanded, Spacer',
        builder: (_) => const RowColumnDemo(),
      ),
      Demo(
        title: 'Container & decoration',
        subtitle: 'Padding, margin, border, gradient, shadow',
        builder: (_) => const ContainerDemo(),
      ),
      Demo(
        title: 'Stack & Positioned',
        subtitle: 'Overlapping/absolute layout, badges',
        builder: (_) => const StackDemo(),
      ),
      Demo(
        title: 'Wrap & FilterChips',
        subtitle: 'Flowing layout that wraps to new lines',
        builder: (_) => const WrapDemo(),
      ),
      Demo(
        title: 'ListView',
        subtitle: 'Lazy lists, dismissible rows, pull-to-refresh',
        builder: (_) => const ListViewDemo(),
      ),
      Demo(
        title: 'GridView',
        subtitle: 'Scrollable 2D grid with a grid delegate',
        builder: (_) => const GridViewDemo(),
      ),
      Demo(
        title: 'Slivers',
        subtitle: 'CustomScrollView & collapsing SliverAppBar',
        builder: (_) => const SliversDemo(),
      ),
      Demo(
        title: 'Responsive layout',
        subtitle: 'LayoutBuilder & MediaQuery breakpoints',
        builder: (_) => const ResponsiveDemo(),
      ),
    ],
  ),
  DemoCategory(
    name: 'Theming & style',
    icon: Icons.palette,
    demos: [
      Demo(
        title: 'Theming & dark mode',
        subtitle: 'ColorScheme.fromSeed, app-wide theme toggle',
        builder: (_) => const ThemingDemo(),
      ),
      Demo(
        title: 'Text & typography',
        subtitle: 'Type scale, TextStyle, rich text, overflow',
        builder: (_) => const TextStylesDemo(),
      ),
    ],
  ),
  DemoCategory(
    name: 'State management',
    icon: Icons.account_tree,
    demos: [
      Demo(
        title: 'setState & lifting state',
        subtitle: 'Single source of truth, data down / events up',
        builder: (_) => const SetStateDemo(),
      ),
      Demo(
        title: 'ValueNotifier',
        subtitle: 'Surgical rebuilds with ValueListenableBuilder',
        builder: (_) => const ValueNotifierDemo(),
      ),
      Demo(
        title: 'InheritedWidget',
        subtitle: 'The React-Context primitive under .of(context)',
        builder: (_) => const InheritedWidgetDemo(),
      ),
      Demo(
        title: 'ChangeNotifier',
        subtitle: 'A reusable model with notifyListeners()',
        builder: (_) => const ChangeNotifierDemo(),
      ),
      Demo(
        title: 'provider package',
        subtitle: 'watch / read / Consumer over a ChangeNotifier',
        builder: (_) => const ProviderDemo(),
      ),
    ],
  ),
  DemoCategory(
    name: 'Navigation',
    icon: Icons.navigation,
    demos: [
      Demo(
        title: 'Navigation basics',
        subtitle: 'push/pop, pass data forward & return a result',
        builder: (_) => const NavigationBasicsDemo(),
      ),
      Demo(
        title: 'Named routes',
        subtitle: 'pushNamed + onGenerateRoute router table',
        builder: (_) => const NamedRoutesDemo(),
      ),
      Demo(
        title: 'Tabs · Drawer · BottomNav',
        subtitle: 'The three app-shell navigation patterns',
        builder: (_) => const TabsDrawerDemo(),
      ),
    ],
  ),
  DemoCategory(
    name: 'Async & data',
    icon: Icons.cloud,
    demos: [
      Demo(
        title: 'FutureBuilder',
        subtitle: 'Declarative loading / error / data states',
        builder: (_) => const FutureBuilderDemo(),
      ),
      Demo(
        title: 'StreamBuilder',
        subtitle: 'Render values that change over time',
        builder: (_) => const StreamBuilderDemo(),
      ),
      Demo(
        title: 'HTTP & JSON',
        subtitle: 'Fetch a REST API and parse into models',
        builder: (_) => const HttpDemo(),
      ),
    ],
  ),
  DemoCategory(
    name: 'Forms & input',
    icon: Icons.edit_note,
    demos: [
      Demo(
        title: 'TextField & controllers',
        subtitle: 'Controllers, focus, keyboard types, formatters',
        builder: (_) => const TextFieldDemo(),
      ),
      Demo(
        title: 'Form validation',
        subtitle: 'Form + GlobalKey + per-field validators',
        builder: (_) => const FormValidationDemo(),
      ),
    ],
  ),
  DemoCategory(
    name: 'Animation',
    icon: Icons.animation,
    demos: [
      Demo(
        title: 'Implicit animations',
        subtitle: 'AnimatedContainer & friends — the easy 90%',
        builder: (_) => const ImplicitAnimationDemo(),
      ),
      Demo(
        title: 'Explicit animations',
        subtitle: 'AnimationController, Tween, AnimatedBuilder',
        builder: (_) => const ExplicitAnimationDemo(),
      ),
      Demo(
        title: 'Hero animations',
        subtitle: 'Shared-element transitions between screens',
        builder: (_) => const HeroDemo(),
      ),
    ],
  ),
  DemoCategory(
    name: 'Interaction',
    icon: Icons.touch_app,
    demos: [
      Demo(
        title: 'Gestures & drag-drop',
        subtitle: 'GestureDetector, InkWell, Draggable/DragTarget',
        builder: (_) => const GesturesDemo(),
      ),
    ],
  ),
  DemoCategory(
    name: 'Platform & lifecycle',
    icon: Icons.devices,
    demos: [
      Demo(
        title: 'Persistence',
        subtitle: 'shared_preferences key/value store',
        builder: (_) => const SharedPrefsDemo(),
      ),
      Demo(
        title: 'Widget lifecycle',
        subtitle: 'initState → build → didUpdateWidget → dispose',
        builder: (_) => const LifecycleDemo(),
      ),
      Demo(
        title: 'Cupertino (iOS) widgets',
        subtitle: 'iOS-styled widgets & adaptive constructors',
        builder: (_) => const CupertinoDemo(),
      ),
    ],
  ),
];

/// Total demo count, shown on the home screen header.
int get demoCount =>
    catalog.fold(0, (sum, category) => sum + category.demos.length);
