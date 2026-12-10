import './style.css';
import { installStaleGuard } from './stale';
import { App } from './ui/app';

installStaleGuard();
new App(document.getElementById('app') as HTMLElement);
