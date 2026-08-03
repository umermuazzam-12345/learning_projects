# Angular Mastery Course — For React Developers

A comprehensive, chapter-wise guide to mastering Angular, with React equivalents for every concept.

## Prerequisites
- JavaScript/TypeScript fundamentals
- React experience (you already have this!)
- Node.js & npm installed

## Course Structure

| # | Chapter | Key Concepts |
|---|---------|-------------|
| 01 | [Introduction & Setup](chapters/01-introduction-and-setup.md) | What is Angular, CLI, project structure |
| 02 | [Components & Templates](chapters/02-components-and-templates.md) | Creating components, template syntax |
| 03 | [Data Binding](chapters/03-data-binding.md) | Interpolation, property, event, two-way binding |
| 04 | [Directives](chapters/04-directives.md) | ngIf, ngFor, ngSwitch, custom directives |
| 05 | [Pipes](chapters/05-pipes.md) | Built-in pipes, custom pipes, pure vs impure |
| 06 | [Component Communication](chapters/06-component-communication.md) | @Input, @Output, ViewChild, content projection |
| 07 | [Lifecycle Hooks](chapters/07-lifecycle-hooks.md) | ngOnInit, ngOnChanges, ngOnDestroy, etc. |
| 08 | [Services & Dependency Injection](chapters/08-services-and-di.md) | Injectable, providers, singleton services |
| 09 | [RxJS & Observables](chapters/09-rxjs-and-observables.md) | Observables, operators, subjects, async pipe |
| 10 | [Routing & Navigation](chapters/10-routing-and-navigation.md) | RouterModule, route params, guards, lazy loading |
| 11 | [Forms — Template-Driven](chapters/11-forms-template-driven.md) | ngModel, validation, form submission |
| 12 | [Forms — Reactive](chapters/12-forms-reactive.md) | FormGroup, FormControl, validators, dynamic forms |
| 13 | [HTTP Client](chapters/13-http-client.md) | HttpClient, interceptors, error handling |
| 14 | [State Management](chapters/14-state-management.md) | Services as stores, NgRx basics, signals |
| 15 | [Modules & Lazy Loading](chapters/15-modules-and-lazy-loading.md) | NgModules, feature modules, standalone components |
| 16 | [Authentication & Route Guards](chapters/16-authentication-and-guards.md) | Auth service, JWT, guards, interceptors |
| 17 | [Testing](chapters/17-testing.md) | Jasmine, Karma, unit & integration tests |
| 18 | [Deployment & Best Practices](chapters/18-deployment-and-best-practices.md) | Build optimization, patterns, production tips |

## How to Use This Course

1. **Read each chapter sequentially** — concepts build on each other
2. **Look at the React equivalent** in each section to map your existing knowledge
3. **Type out the Angular code** (don't copy-paste) to build muscle memory
4. **Build the mini-projects** suggested at the end of chapters

## Quick Mental Model

| React | Angular |
|-------|---------|
| JSX | HTML Templates |
| useState/useReducer | Component properties + Signals |
| useEffect | Lifecycle hooks (ngOnInit, ngOnDestroy) |
| useContext | Services + Dependency Injection |
| React Router | Angular Router (built-in) |
| Axios/fetch | HttpClient (built-in) |
| Redux/Zustand | NgRx / Services as stores |
| CSS Modules | Component-scoped styles (built-in) |
| Props | @Input() |
| Callback props | @Output() + EventEmitter |
| npm create vite@latest | ng new |

Happy learning! 🚀
