# Code by others in Homebrew (SPAppstore)

`LICENSE.md` covers this project's own code. These parts keep their own licences.

## USB VBF packaging (`ihu/vbf.py`)

Adapted from `ihu/vbf.py` in
[Sensus-CarPlay-Core revision 4a2a4472beaddcebf965c904a5e8ebe85936e5bf](https://github.com/nis057489/Sensus-CarPlay-Core/blob/4a2a4472beaddcebf965c904a5e8ebe85936e5bf/ihu/vbf.py),
originally SPAppstore's file-deployment VBF tool by aaayd. The upstream tool
credits madboydwg's [vbf-usb-pack](https://github.com/madboydwg/vbf-usb-pack)
for the container layout.

Licensed under [PolyForm Noncommercial 1.0.0](LICENSE.md):
<https://polyformproject.org/licenses/noncommercial/1.0.0/>.

Required Notice: Copyright (c) 2026 aaayd (https://github.com/aaayd)

The local changes add provenance and licence notices, clarify the help text,
and require ASCII digits and full-string matches for the CLI's part number
and version letters. The deployment layout and compression follow the pinned
upstream implementation.

## CA list (`cacert.pem` in the package)

Mozilla's list of certificate authorities, under the Mozilla Public License 2.0: <https://www.mozilla.org/MPL/2.0/>.

## OpenIHU SDK (`ihu/openihu/`)

    MIT License
    
    Copyright (c) 2026 X119 and OpenIHU contributors
    
    Permission is hereby granted, free of charge, to any person obtaining a copy
    of this software and associated documentation files (the "Software"), to deal
    in the Software without restriction, including without limitation the rights
    to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
    copies of the Software, and to permit persons to whom the Software is
    furnished to do so, subject to the following conditions:
    
    The above copyright notice and this permission notice shall be included in all
    copies or substantial portions of the Software.
    
    THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
    IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
    FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
    AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
    LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
    OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
    SOFTWARE.

## BearSSL

    Copyright (c) 2016 Thomas Pornin <pornin@bolet.org>
    
    Permission is hereby granted, free of charge, to any person obtaining 
    a copy of this software and associated documentation files (the
    "Software"), to deal in the Software without restriction, including
    without limitation the rights to use, copy, modify, merge, publish,
    distribute, sublicense, and/or sell copies of the Software, and to
    permit persons to whom the Software is furnished to do so, subject to
    the following conditions:
    
    The above copyright notice and this permission notice shall be 
    included in all copies or substantial portions of the Software.
    
    THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, 
    EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
    MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND 
    NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS
    BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN
    ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN
    CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
    SOFTWARE.
