/** 지금 스토어 앱(안드로이드·아이폰 껍데기) 안에서 돌고 있는지. 브라우저(깃허브 페이지)에서는 늘 false */
import { Capacitor } from '@capacitor/core';

export const isNativeApp = (): boolean => Capacitor.isNativePlatform();
/** 'android' | 'ios' | 'web' */
export const platform = (): string => Capacitor.getPlatform();
