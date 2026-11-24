// This file is generated and will be overwritten automatically.

#import <Foundation/Foundation.h>
#import <MapboxCommon/MBXHttpServiceCancellationCallback.h>

@protocol MBXCancelable;
@protocol MBXHttpServiceInterceptorInterface;
@protocol MBXHttpServiceInterface;

/**
 * HTTP service factory.
 *
 * This class is used to get a pointer/reference to HTTP service platform implementation.
 */
NS_SWIFT_NAME(HttpServiceFactory)
__attribute__((visibility ("default")))
@interface MBXHttpServiceFactory : NSObject

// This class provides custom init which should be called
- (nonnull instancetype)init NS_UNAVAILABLE;

// This class provides custom init which should be called
+ (nonnull instancetype)new NS_UNAVAILABLE;

/**
 * Sets an interceptor for the current HTTP service instance.
 *
 * @param interceptor The interceptor to be set.
 */
+ (void)setHttpServiceInterceptorForInterceptor:(nullable id<MBXHttpServiceInterceptorInterface>)interceptor;
/**
 * Sets the cancellation callback for HTTP request events
 *
 * @param callback The callback for cancellations to be set.
 * @return An automatic cancellation object. You should not get notifications
 * after you call cancel on this object. Setting a new callback will invalidate old Cancelable objects.
 */
+ (nonnull id<MBXCancelable>)setCancellationCallbackForCallback:(nonnull MBXHttpServiceCancellationCallback)callback __attribute((ns_returns_retained));
/**
 * Set maximum number of requests to a single host for the current HTTP service instance.
 *
 * @param max Maximum number of requests.
 *
 * Default value for cURL is 0 (which means unlimited)
 * Default value for OkHttp is unspecified
 * Default value for NSURLSession is 8
 */
+ (void)setMaxRequestsPerHostForMax:(uint8_t)max;
/**
 * [EXPERIMENTAL] This is an experimental API and can be changed without notice.
 * Evicts all idle connections from the connection pool of the current HTTP service instance.
 *
 * This forces subsequent requests to establish fresh connections. Active, in-flight requests are unaffected and
 * will complete normally.
 *
 * Explicit eviction is backend-dependent. If the underlying HTTP client does not support manual pool management,
 * this method acts as a no-op and emits a warning log.
 */
+ (void)evictAllConnections;

@end
