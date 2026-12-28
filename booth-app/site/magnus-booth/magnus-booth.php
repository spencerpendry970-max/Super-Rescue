<?php
/**
 * Plugin Name: Magnus Flow 360 Reels
 * Description: Gives each 360 booth guest a private page for their reel, opened from the QR code on the booth tablet.
 * Version: 1.0
 * Author: Magnus Flow
 * Requires PHP: 7.4
 */
if ( ! defined( 'ABSPATH' ) ) exit;

// Only the booth app knows the key. This is its fingerprint, which cannot be turned back into the key.
const MAGNUS_BOOTH_KEY_SHA256 = '441643fa0c6076f02b40eb7bccd0bbb8eb6b1dd8079ddd7a017969c0c51a92d0';
const MAGNUS_BOOTH_MAX_BYTES  = 25 * 1024 * 1024;

function magnus_booth_file( $code ) {
	$up = wp_upload_dir( null, false );
	return array( $up['basedir'] . "/magnus-reels/$code.mp4", $up['baseurl'] . "/magnus-reels/$code.mp4" );
}

function magnus_booth_state( $code ) {
	list( $file, $url ) = magnus_booth_file( $code );
	clearstatcache();
	return is_file( $file ) ? array( 'ready' => true, 'url' => $url . '?v=' . filemtime( $file ) ) : array( 'ready' => false );
}

add_action( 'rest_api_init', function () {
	register_rest_route( 'magnus-booth/v1', '/reel/(?P<code>[A-Za-z0-9]{12})', array(
		'methods'             => 'POST',
		'callback'            => 'magnus_booth_receive',
		'permission_callback' => function ( $r ) {
			return hash_equals( MAGNUS_BOOTH_KEY_SHA256, hash( 'sha256', (string) $r->get_header( 'x_booth_key' ) ) );
		},
	) );
} );

function magnus_booth_receive( $r ) {
	$body = $r->get_body();
	if ( strlen( $body ) > MAGNUS_BOOTH_MAX_BYTES ) return new WP_Error( 'too_big', 'That reel is too big', array( 'status' => 413 ) );
	if ( substr( $body, 4, 4 ) !== 'ftyp' || ! hash_equals( hash( 'sha256', $body ), (string) $r->get_header( 'x_reel_sha256' ) ) )
		return new WP_Error( 'damaged', 'The reel did not arrive whole', array( 'status' => 422 ) );
	list( $file ) = magnus_booth_file( $r['code'] );
	$dir = dirname( $file );
	if ( ! wp_mkdir_p( $dir ) ) return new WP_Error( 'storage', 'The site could not save the reel', array( 'status' => 500 ) );
	if ( ! file_exists( "$dir/index.html" ) ) file_put_contents( "$dir/index.html", '' );
	$tmp = $file . '.' . wp_generate_password( 8, false ) . '.tmp';
	if ( file_put_contents( $tmp, $body ) !== strlen( $body ) || ! rename( $tmp, $file ) ) {
		@unlink( $tmp );
		return new WP_Error( 'storage', 'The site could not save the reel', array( 'status' => 500 ) );
	}
	return array( 'ok' => true );
}

// The guest page is answered early, so it also works while the rest of the site is still "coming soon".
add_action( 'init', function () {
	$path = substr( (string) wp_parse_url( $_SERVER['REQUEST_URI'] ?? '', PHP_URL_PATH ), strlen( (string) wp_parse_url( home_url(), PHP_URL_PATH ) ) );
	if ( ! preg_match( '#^/reel/([A-Za-z0-9]{12})/?$#', $path, $m ) ) return;
	nocache_headers();
	header( 'X-Robots-Tag: noindex, nofollow' );
	header( 'Referrer-Policy: no-referrer' );
	$state = magnus_booth_state( $m[1] );
	if ( isset( $_GET['check'] ) ) wp_send_json( $state );
	status_header( 200 );
	header( 'Content-Type: text/html; charset=utf-8' );
	$img  = plugins_url( 'img', __FILE__ );
	$shop = get_option( 'wpcom_public_coming_soon' ) || get_option( 'wpcom_coming_soon' ) || (int) get_option( 'blog_public' ) < 0 ? '' : home_url( '/' );
	require __DIR__ . '/page.php';
	exit;
}, 0 );
