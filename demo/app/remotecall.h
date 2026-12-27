#import <Foundation/Foundation.h>

NS_ASSUME_NONNULL_BEGIN

/// Runs the RemoteCall overlay demo against SpringBoard.
/// stage 0 = finding SpringBoard, 1 = session established (calls starting).
/// Returns 0 on success.
int rc_run(void (^ _Nullable progress)(NSInteger stage));
void rc_set_log_sink(void (^ _Nullable sink)(NSString *line));

NS_ASSUME_NONNULL_END
