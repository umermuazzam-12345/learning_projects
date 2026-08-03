import 'package:flutter/material.dart';

/// App shell navigation — TabBar, Drawer, and NavigationBar (bottom nav) all in
/// one screen. These are the three standard ways users move between top-level
/// sections. Manages its own Scaffold so it can own the AppBar tabs/drawer.
class TabsDrawerDemo extends StatefulWidget {
  const TabsDrawerDemo({super.key});

  @override
  State<TabsDrawerDemo> createState() => _TabsDrawerDemoState();
}

class _TabsDrawerDemoState extends State<TabsDrawerDemo> {
  int _navIndex = 0; // which bottom-nav destination is selected

  @override
  Widget build(BuildContext context) {
    // DefaultTabController wires the TabBar (in the AppBar) to the TabBarView
    // (in the body) without manually creating a TabController.
    return DefaultTabController(
      length: 3,
      child: Scaffold(
        appBar: AppBar(
          title: const Text('Tabs · Drawer · BottomNav'),
          bottom: const TabBar(
            tabs: [
              Tab(icon: Icon(Icons.photo), text: 'Photos'),
              Tab(icon: Icon(Icons.music_note), text: 'Music'),
              Tab(icon: Icon(Icons.video_library), text: 'Video'),
            ],
          ),
        ),
        // Drawer: the slide-in side menu (hamburger appears automatically).
        drawer: Drawer(
          child: ListView(
            padding: EdgeInsets.zero,
            children: [
              DrawerHeader(
                decoration: BoxDecoration(
                  color: Theme.of(context).colorScheme.primaryContainer,
                ),
                child: const Text('Drawer header'),
              ),
              ListTile(
                leading: const Icon(Icons.settings),
                title: const Text('Settings'),
                onTap: () => Navigator.pop(context),
              ),
              ListTile(
                leading: const Icon(Icons.help),
                title: const Text('Help'),
                onTap: () => Navigator.pop(context),
              ),
            ],
          ),
        ),
        // TabBarView: one page per tab, swipeable.
        body: const TabBarView(
          children: [
            _CenteredIcon(Icons.photo, 'Photos tab'),
            _CenteredIcon(Icons.music_note, 'Music tab'),
            _CenteredIcon(Icons.video_library, 'Video tab'),
          ],
        ),
        // NavigationBar: Material 3 bottom navigation (state we manage ourselves).
        bottomNavigationBar: NavigationBar(
          selectedIndex: _navIndex,
          onDestinationSelected: (i) => setState(() => _navIndex = i),
          destinations: const [
            NavigationDestination(icon: Icon(Icons.home), label: 'Home'),
            NavigationDestination(icon: Icon(Icons.search), label: 'Search'),
            NavigationDestination(icon: Icon(Icons.person), label: 'Profile'),
          ],
        ),
      ),
    );
  }
}

class _CenteredIcon extends StatelessWidget {
  const _CenteredIcon(this.icon, this.label);
  final IconData icon;
  final String label;

  @override
  Widget build(BuildContext context) {
    return Center(
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(icon, size: 64),
          const SizedBox(height: 12),
          Text(label, style: Theme.of(context).textTheme.titleLarge),
        ],
      ),
    );
  }
}
