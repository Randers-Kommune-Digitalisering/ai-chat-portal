import axios from 'axios';

var USER_INFO = null;

export const fetchUserInfoFromBackend = () => {
  // Use an origin-absolute URL so navigation to a subpath (e.g. /foo/) doesn't
  // accidentally turn this into /foo/api/userinfo.
  const url = new URL('/api/userinfo', window.location.origin).toString();
  return axios.get(url);
};

export async function fetchUserInfo() {
    if (!USER_INFO) {
      console.log('Fetching user info from backend...');
      const res = await fetchUserInfoFromBackend();
      USER_INFO = res.data;
    }
    return USER_INFO;
}