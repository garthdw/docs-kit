module github.com/garthdw/docs-kit/testdata/site/docs-site

go 1.21

require github.com/garthdw/docs-kit v0.0.0

// The kit's own checkout, so CI tests the commit it runs on.
replace github.com/garthdw/docs-kit => ../../..
