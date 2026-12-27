// Optional diagnostic target. Only the window created for --ui-test is
// eligible. No screen, desktop or foreign process is a capture source.
#import <AppKit/AppKit.h>
#import <ScreenCaptureKit/ScreenCaptureKit.h>

void saveOwnWindow(NSWindow *window,NSString *path) {
    CGWindowID identifier=(CGWindowID)window.windowNumber;
    NSRect viewport=[window.contentView convertRectToBacking:window.contentView.bounds];
    [SCShareableContent getCurrentProcessShareableContentWithCompletionHandler:^(SCShareableContent *content,NSError *err){
        SCWindow *own=nil;
        for(SCWindow *w in content.windows)if(w.windowID==identifier){own=w;break;}
        if(!own){NSLog(@"KIX window unavailable: %@",err);exit(3);}
        SCContentFilter *filter=[[SCContentFilter alloc] initWithDesktopIndependentWindow:own];
        SCStreamConfiguration *config=[SCStreamConfiguration new];
        config.width=NSWidth(viewport);
        config.height=NSHeight(viewport);
        config.showsCursor=NO;
        config.ignoreShadowsSingleWindow=YES;
        config.captureResolution=SCCaptureResolutionBest;
        [SCScreenshotManager captureImageWithFilter:filter configuration:config completionHandler:^(CGImageRef image,NSError *error){
            if(!image){NSLog(@"Could not sample KIX: %@",error);exit(3);}
            NSBitmapImageRep *bitmap=[[NSBitmapImageRep alloc]initWithCGImage:image];
            NSData *file=[bitmap representationUsingType:NSBitmapImageFileTypePNG properties:@{}];
            if(![file writeToFile:path atomically:YES])exit(3);
            fprintf(stderr,"KIX composited window %zu x %zu\n",CGImageGetWidth(image),CGImageGetHeight(image));
            dispatch_async(dispatch_get_main_queue(), ^{[NSApp terminate:nil];});
        }];
    }];
}
